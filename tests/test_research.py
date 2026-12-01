import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError
from scripts import research

QUESTION = {'question': '체포 시 필요한 절차는?', 'country': '대한민국', 'period': '1995년'}


class ResearchTests(unittest.TestCase):
    def call(self, payload=None, error=None):
        opener = MagicMock()
        if error:
            opener.open.side_effect = error
        else:
            opener.open.return_value.__enter__.return_value.read.return_value = json.dumps(payload).encode()
        with patch.dict(os.environ, {'YOUCOM_API_KEY': 'test-only-key'}), patch.object(research, 'build_opener', return_value=opener):
            result = research.research_question(QUESTION, 'youcom')
        return result, opener

    def test_success_keeps_sources_and_requires_review(self):
        source = {'url': 'https://example.org/law', 'title': 'Law'}
        result, opener = self.call({'output': {'content': '출처가 있는 보고서', 'sources': [source]}})
        self.assertEqual(result['status'], 'researched')
        self.assertTrue(result['review_required'])
        self.assertEqual(result['sources'], [dict(source, source_index=1)])
        request = opener.open.call_args.args[0]
        self.assertEqual(request.full_url, research.ENDPOINT)
        self.assertEqual(request.get_method(), 'POST')
        body = json.loads(request.data)
        self.assertEqual(body['research_effort'], 'lite')
        self.assertIn('대한민국', body['input'])
        self.assertIn('1995년', body['input'])
        self.assertEqual(request.get_header('X-api-key'), 'test-only-key')
        self.assertNotIn('test-only-key', json.dumps(result))

    def test_disabled_and_missing_key_never_call_network(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(research, 'build_opener') as network:
            self.assertEqual(research.research_question(QUESTION)['reason'], 'disabled')
            self.assertEqual(research.research_question(QUESTION, 'youcom')['reason'], 'missing_api_key')
            network.assert_not_called()

    def test_service_errors_fall_back_without_leaking_body(self):
        for code in (401, 403, 429, 500):
            with self.subTest(code=code):
                result, opener = self.call(error=HTTPError(research.ENDPOINT, code, 'secret', {}, io.BytesIO(b'secret')))
                self.assertEqual(result['reason'], f'http_{code}')
                self.assertEqual(result['status'], 'unverified')
                self.assertNotIn('secret', json.dumps(result))
                self.assertEqual(opener.open.call_count, 1)
        for error, reason in [(TimeoutError(), 'timeout'), (URLError('secret'), 'network_error')]:
            self.assertEqual(self.call(error=error)[0]['reason'], reason)

    def test_bad_payload_and_missing_citations_are_not_verified(self):
        for payload in (None, {}, {'output': {'content': ''}}, {'output': {'content': 'a', 'sources': 'bad'}}):
            self.assertEqual(self.call(payload)[0]['reason'], 'invalid_response')
        for sources in ([], [{'url': 'javascript:bad'}], [{'url': 'https://user:pass@example.org'}]):
            result, _ = self.call({'output': {'content': 'unsupported claim', 'sources': sources}})
            self.assertEqual(result['reason'], 'no_sources')
            self.assertEqual(result['status'], 'unverified')

    def test_redirect_is_not_followed(self):
        self.assertIsNone(research.NoRedirect().redirect_request(None, None, 302, '', {}, 'https://other.example'))

    def test_cli_fallback_and_existing_output_protection(self):
        with tempfile.TemporaryDirectory() as temp:
            questions = Path(temp) / 'questions.json'
            output = Path(temp) / 'result.json'
            questions.write_text(json.dumps([QUESTION]))
            command = [sys.executable, str(Path(research.__file__)), str(questions), '--output', str(output), '--provider', 'youcom']
            env = dict(os.environ, YOUCOM_API_KEY='')
            first = subprocess.run(command, env=env, capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(json.loads(output.read_text())['results'][0]['reason'], 'missing_api_key')
            original = output.read_bytes()
            self.assertNotEqual(subprocess.run(command, env=env, capture_output=True).returncode, 0)
            self.assertEqual(output.read_bytes(), original)

    def test_input_validation(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'input.json'
            for data in ([], [QUESTION] * 6, [{}], [dict(QUESTION, country='')], 'text'):
                path.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    research.load_questions(path)
