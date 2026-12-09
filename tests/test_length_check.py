import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts import length_check


class LengthCheckTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.patcher = patch.object(length_check, 'ROOT_DIR', self.root)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)
        self.output = self.root / 'projects/첫-작품/output'
        self.output.mkdir(parents=True)

    def write_drafts(self, first, final):
        (self.output / 'step_07_first_draft_full.md').write_text(first, encoding='utf-8')
        (self.output / 'final_screenplay.md').write_text(final, encoding='utf-8')

    def run_check(self):
        output = io.StringIO()
        with redirect_stdout(output):
            code = length_check.check_length('첫-작품')
        return code, output.getvalue()

    def test_scene_heading_variants_count_lines_not_scene_numbers(self):
        text = ('S#12\n## S#12.\n### S#12\n**S#12**\n  * ## S#13.\n'
                '대사 속 S#14\n> S#15\nS#번호\ns#16\nS#\n')
        scenes, _, _ = length_check.measure_text(text)
        self.assertEqual(scenes, 5)

    def test_non_whitespace_count_includes_markdown_and_unicode(self):
        text = '## S#1.\r\n가 나\t다\u00a0라\u3000마\n'
        self.assertEqual(length_check.measure_text(text), (1, 11, 11.0))

    def test_equal_length_passes_despite_changed_scene_count(self):
        self.write_drafts('S#1\nS#2\n', 'S#1\n가나다\n')
        code, output = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn('1고: 2씬, 공백 제외 6자, 씬당 3.00자', output)
        self.assertIn('최종: 1씬, 공백 제외 6자, 씬당 6.00자', output)
        self.assertIn('변화: -1씬, 공백 제외 +0자, 씬당 +3.00자', output)
        self.assertNotIn('[경고]', output)

    def test_longer_final_passes(self):
        self.write_drafts('S#1\n가', 'S#1\n가나다')
        code, output = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn('공백 제외 +2자', output)

    def test_shorter_final_warns_with_exact_drop(self):
        self.write_drafts('S#1\n가나다', 'S#1\n가')
        code, output = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn('공백 제외 -2자', output)
        self.assertIn('[경고] 최종 시나리오가 1고보다 공백 제외 2자 줄었습니다.', output)

    def test_zero_scenes_and_empty_files_do_not_divide_by_zero(self):
        self.assertEqual(length_check.measure_text('가 나'), (0, 2, 0.0))
        self.write_drafts('', '')
        code, output = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn('0씬, 공백 제외 0자, 씬당 0.00자', output)

    def test_either_or_both_missing_files_return_two(self):
        names = ('step_07_first_draft_full.md', 'final_screenplay.md')
        for missing in ((names[0],), (names[1],), names):
            with self.subTest(missing=missing):
                self.write_drafts('S#1', 'S#1')
                for name in missing:
                    (self.output / name).unlink()
                code, output = self.run_check()
                self.assertEqual(code, 2)
                for name in missing:
                    self.assertIn(f'파일이 없습니다: {self.output / name}', output)

    def test_invalid_project_names_are_rejected_before_reading(self):
        for name in ('../escaped', str(self.root / 'absolute'), 'nested/name',
                     '..', '.', '', '   ', 'nested\\name', 'bad\0name'):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    length_check.check_length(name)
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            length_check.main(['../escaped'])
        self.assertEqual(error.exception.code, 2)

    def test_cli_uses_script_root_and_preserves_manuscripts(self):
        scripts = self.root / 'scripts'
        scripts.mkdir()
        script = scripts / 'length_check.py'
        script.write_bytes(Path(length_check.__file__).read_bytes())
        for first, final, expected in (('S#1\n가', 'S#1\n가나', 0),
                                       ('S#1\n가나', 'S#1\n가', 1)):
            with self.subTest(expected=expected):
                self.write_drafts(first, final)
                before = {path: path.read_bytes() for path in self.output.iterdir()}
                result = subprocess.run(
                    [sys.executable, '-X', 'utf8', str(script), '첫-작품'],
                    cwd=self.output, capture_output=True, encoding='utf-8')
                self.assertEqual(result.returncode, expected, result.stderr)
                self.assertIn('프로젝트: 첫-작품', result.stdout)
                self.assertIn('변화:', result.stdout)
                self.assertEqual(before, {path: path.read_bytes() for path in self.output.iterdir()})
        (self.output / 'final_screenplay.md').unlink()
        result = subprocess.run(
            [sys.executable, '-X', 'utf8', str(script), '첫-작품'],
            cwd=self.output, capture_output=True, encoding='utf-8')
        self.assertEqual(result.returncode, 2, result.stderr)


if __name__ == '__main__':
    unittest.main()
