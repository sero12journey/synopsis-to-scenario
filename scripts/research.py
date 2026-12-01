"""Optional, bounded You.com research for STEP 5; Python standard library only."""
import argparse
import json
import os
import socket
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ENDPOINT = 'https://api.you.com/v1/research'
MAX_RESPONSE_BYTES = 2_000_000


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # Never forward the API key to another destination.


def load_questions(path):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    if not isinstance(data, list) or not 1 <= len(data) <= 5:
        raise ValueError('질문은 1~5개인 JSON 배열이어야 합니다.')
    for item in data:
        if not isinstance(item, dict):
            raise ValueError('각 질문은 객체여야 합니다.')
        for field in ('question', 'country', 'period'):
            value = item.get(field)
            if not isinstance(value, str) or not value.strip() or len(value) > 2000:
                raise ValueError(f'{field}: 1~2000자의 문자열이 필요합니다.')
    return [{field: item[field] for field in ('question', 'country', 'period')} for item in data]


def research_question(question, provider='none', timeout=45):
    result = dict(question, status='unverified', reason='disabled', content='', sources=[],
                  review_required=True)
    if provider == 'none':
        return result
    if provider != 'youcom':
        raise ValueError('지원하지 않는 조사 제공자입니다.')
    key = os.environ.get('YOUCOM_API_KEY', '').strip()
    if not key:
        result['reason'] = 'missing_api_key'
        return result
    prompt = (f"질문: {question['question']}\n적용 국가: {question['country']}\n"
              f"적용 시대: {question['period']}\n한국어로 답하라. 공식·1차 출처를 우선하고 "
              '주장별 출처, 자료의 적용 국가와 시점, 불확실성 및 상충 근거를 명시하라. '
              '확인할 수 없는 사실을 추측으로 채우지 마라.')
    request = Request(ENDPOINT, data=json.dumps({'input': prompt, 'research_effort': 'lite'}).encode(),
                      headers={'X-API-Key': key, 'Content-Type': 'application/json'}, method='POST')
    try:
        with build_opener(NoRedirect()).open(request, timeout=timeout) as response:
            raw = response.read(MAX_RESPONSE_BYTES + 1)
        if len(raw) > MAX_RESPONSE_BYTES:
            raise ValueError('response too large')
        payload = json.loads(raw)
        output = payload.get('output') if isinstance(payload, dict) else None
        if not isinstance(output, dict) or not isinstance(output.get('content'), str) or not output['content'].strip():
            raise ValueError('missing content')
        sources = output.get('sources', [])
        if not isinstance(sources, list):
            raise ValueError('invalid sources')
        usable_sources = []
        for source_index, source in enumerate(sources, 1):
            if not isinstance(source, dict) or not isinstance(source.get('url'), str):
                continue
            url = urlsplit(source['url'])
            if url.scheme in ('http', 'https') and url.netloc and not url.username and not url.password:
                usable_sources.append(dict(source, source_index=source_index))
        result.update(content=output['content'], sources=usable_sources)
        if usable_sources:
            result.update(status='researched', reason=None)
        else:
            result['reason'] = 'no_sources'
    except HTTPError as exc:
        result['reason'] = f'http_{exc.code}'
        exc.close()
    except (TimeoutError, socket.timeout):
        result['reason'] = 'timeout'
    except (URLError, OSError):
        result['reason'] = 'network_error'
    except (ValueError, UnicodeError):
        result['reason'] = 'invalid_response'
    return result


def main():
    parser = argparse.ArgumentParser(description='STEP 5 사실 조사 (기본: 외부 호출 없음)')
    parser.add_argument('questions', type=Path, help='question/country/period 객체 배열 JSON')
    parser.add_argument('--provider', choices=('none', 'youcom'), default='none')
    parser.add_argument('--output', type=Path, required=True, help='새 결과 JSON 파일 (덮어쓰기 금지)')
    parser.add_argument('--timeout', type=int, default=45, help='질문당 제한 시간: 1~60초')
    args = parser.parse_args()
    if not 1 <= args.timeout <= 60:
        parser.error('--timeout은 1~60초여야 합니다.')
    try:
        questions = load_questions(args.questions)
        # Reserve output before any paid requests; existing results are never overwritten.
        with args.output.open('x', encoding='utf-8') as output:
            results = [research_question(q, args.provider, args.timeout) for q in questions]
            json.dump({'provider': args.provider, 'created_at': datetime.now(timezone.utc).isoformat(),
                       'results': results}, output, ensure_ascii=False, indent=2)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    count = sum(item['status'] == 'researched' for item in results)
    print(f'조사 자료 확보: {count}/{len(results)}. 나머지는 미검증. 모든 결과는 출처 검토가 필요합니다.')
    print(f'저장: {args.output}')


if __name__ == '__main__':
    main()
