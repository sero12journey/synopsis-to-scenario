# STEP 5 선택적 사실 조사

이슈 #2의 제안을 바탕으로 추가한 기능이다. 기본 워크플로우와 초기화에는 API 키가
필요 없다. 외부 조사는 사용자 선택이며 You.com 이용 요금은 제공자의 현재 요금을 확인한다.

## 실행

저장소 루트에서 작업한다. 초기화된 프로젝트의 `input/research_questions.json`을 만든다.
작품 전문을 넣지 말고 필요한 사실 질문만 작성한다.

```json
[
  {"question": "형사가 피의자를 체포할 때 고지해야 하는 사항은?", "country": "대한민국", "period": "1995년"}
]
```

외부 호출 없이 흐름을 확인하려면:

```bash
python scripts/research.py projects/my-project/input/research_questions.json --output projects/my-project/output/research_01.json
```

You.com을 사용하려면 `YOUCOM_API_KEY`를 환경의 보안 설정에서 등록한다.
키를 채팅·config.yaml·Git에 넣지 않는다. 네트워크가 제한된 환경에서는
`api.you.com` HTTPS 접근이 필요하다.

```bash
python scripts/research.py projects/my-project/input/research_questions.json --provider youcom --output projects/my-project/output/research_02.json
```

LLM에게 결과 파일과 STEP 5 프롬프트를 읽고 트리트먼트에 반영하도록 요청한다.
스크립트는 질문을 자동 추출하거나 시나리오를 집필하지 않는다.

## 결과 읽기

- `researched`: 본문과 HTTP(S) 출처를 받음. 정확성·국가·시대의 일치는 별도로 검토한다.
- `unverified`: 조사 안 함, 키 없음, 인증/네트워크 오류, 시간 초과, 잘못된 응답 또는 출처 없음.
  Writer는 LLM 지식으로 계속하되 미검증임을 명시한다.
- `review_required`: 항상 true. 출처가 붙어도 모든 주장이 검증된 것은 아니다.
- `sources`: 원 출처 정보와 `source_index`(원 배열에서 1부터 시작하는 위치).
  인용 번호를 대조하고 URL 원문이 실제로 주장을 뒷받침하는지 확인한다.
- `country`/`period`: 사용자가 요청한 범위. 자동 검증 결과가 아니다.

`reason`에는 `disabled`, `missing_api_key`, `http_401`, `http_429`, `timeout`,
`network_error`, `invalid_response`, `no_sources` 등의 원인이 기록된다.
키와 서버 오류 본문은 기록하지 않는다. fallback도 결과 저장에 성공하면 종료 코드 0이다.
입력 오류·저장 실패는 0이 아닌 코드로 종료한다. 자동화 시 종료 코드뿐 아니라
각 결과의 status를 읽어야 한다.

질문은 실행당 1~5개, 질문당 API 요청은 1회이며 자동 재시도하지 않는다.
`research_effort=lite`, 기본 제한 45초(옵션 `--timeout 1~60`), 응답 상한 2MB다.
타임아웃은 클라이언트의 소켓 대기 제한으로 서버 작업 취소나 과금 취소를 보장하지 않는다.
기존 파일은 덮어쓰지 않으므로 새 파일명으로 명시적으로 재실행한다.

## API 계약과 검증 범위

공식 `youdotcom` Python SDK 3.7.0의 요청/응답 정의를 참고했다:
https://github.com/youdotcom-oss/youdotcom-python-sdk

현재 공식 SDK의 Research 주소인 `POST https://api.you.com/v1/research`를 사용한다.
이슈에 기재된 이전 호스트 대신 현재 SDK 기본 호스트를 따른다.
인증은 `X-API-Key`, 요청은 `input`/`research_effort`, 응답은 `output.content`와
`output.sources`다. 이 프로젝트는 Python 3.8+ 지원을 유지하기 위해 표준 라이브러리로 호출한다.

```bash
python -m unittest discover -s tests -v
```

테스트는 성공 응답, 키 없음, 인증 실패, 제한/서버 오류, 시간 초과, 출처 없음,
입력 검증, 덮어쓰기 방지 등을 외부 API 없이 확인한다.
실제 유료 API 연결과 답변의 사실성은 API 키가 제공된 환경에서 별도로 확인해야 한다.
