# Codex 구독 기반 CTF 평가·개선 루프

이 문서는 v0.3의 구현 범위와 사용법을 설명한다. 장기 목표와 개발 순서는
[개발 계획](ROADMAP.md), 목표 구조는 [전체 설계](DESIGN.md), 외부 기능의 연결 방식은
[통합 계약](ADAPTER-CONTRACT.md)을 참고한다. 그 문서의 제안 기능은 현재 구현과 구분한다.

2026-10-19. 사용자는 Codex 구독으로 실행하며 이번에는 자동 풀이를 시작하지 않는다고 지정했다.
현재는 코드와 오프라인 검증을 준비한 상태다. 실제 모델 호출 0회, 드림핵 실행·제출 0회다.
모델 가중치 학습이 아니라 문맥·도구·모델 선택 규칙을 개선하는 설계다.
최고 난도까지의 성능 향상은 장기 목표이며 자동으로 보장되는 결과가 아니다.

## 두 반복 과정

```text
풀이: 문제 선택 → 분야 절차 → 선택 모델 → 필요한 관찰 → 후보 → 별도 검산/플랫폼 판정
개선: 실행 기록 → 부족한 점 분류 → 변경 한 가지 → 비교 평가 → 채택 판단 → 다음 버전
```

문제 ID·입력 해시·분야·유형·난도·노출 여부·모델·접근 프로그램·추론 설정·정책/구현 해시·
호출별 원시 이벤트·토큰·시간·실패 상태·후보·판정 근거를 남긴다.
`TIMEOUT`, `CLI_ERROR`, `MODEL_REFUSAL` 같은 관측 상태와 원인 가설을 구분한다.
모델이 선언한 `blocked`는 `MODEL_REPORTED_BLOCKER`이며 확정 원인이 아니다.

## 구현 범위

| 기능 | 상태 |
|---|---|
| 목록 고정, 입력 변경 탐지, dev/holdout 구분 | 구현 |
| 고정 시드로 모델 순서 섞기, 순차 실행 | 구현 |
| Codex 구독 CLI 어댑터, 구조화 응답·JSONL usage 파싱 | 구현; 실호출 검증 전 |
| 선택 문맥·추가 소스 구간 요청의 제한된 반복 | 구현; UTF-8 정적 소스 범위 |
| 부족한 점의 원인 후보, 모델별 정답·토큰·시간 집계 | 구현; 실제 성능 데이터 없음 |
| dev 결과 → 라우팅 후보 → holdout 비교 계획 | `cycle`로 구현 |
| 전체 고정 묶음의 비교와 난도 상승 후보 판정 | 구현; 실제 판정 전 |
| 플랫폼 판정 | 사용자 제공 증거를 실행/후보 해시에 연결; 독립 인증 아님 |
| 웹·바이너리 실행, 디버거·계산기·브라우저 어댑터 | 다음 구현 |
| 코드 수정 → 별도 작업트리 검사 → 회귀 평가 → 활성화 | 다음 구현 |
| 플랫폼 로그인·문제 수집·제출·정기 조사 스케줄 | 미연결 |

기존 MCP 17개 도구는 유지한다. 캠페인 CLI는 선택적으로 실행하는 별도 계층이다.
정적 소스 어댑터가 모든 분야의 문제를 해결한다고 주장하지 않는다.

## 모델 선택 측정

초기 프로필은 `astra = gpt-6-astra + standard`, `sol = gpt-6-sol + standard`,
`sol_daybreak = gpt-6-sol + daybreak_blue`다. Daybreak는 접근 미확인으로 비활성 상태다.
현재 PC는 Codex CLI 0.163.0-alpha.10.2와 ChatGPT 로그인이 확인됐다.
로그인은 특정 모델·프로그램 호출 성공의 증거가 아니다.

[공식 Daybreak 문서](https://developers.openai.com/api/docs/guides/daybreak)는 모델과 접근 프로그램을 구분한다.
`gpt-6-sol`의 Daybreak 요청 값은 `daybreak_blue`다. API 조직/프로젝트 승인과 Codex 구독의 실제
사용 가능 여부를 같다고 가정하지 않는다. 로컬 CLI에는 `--cyber-access-program` 옵션이 있지만
이번에는 접근 시험을 하지 않았다.

거절은 해당 문제의 다른 프로필 실행도 중단하고 범위·접근 조건을 검토한다.
거절을 없애기 위한 재시도나 프롬프트 변형은 최적화하지 않는다.
접근이 확인된 프로필은 사전에 등록한 비교 실험에 포함할 수 있다.

분야/유형/난도별로 같은 dev 문제·반복 수를 비교한다. 기본 선택 규칙은 문제 5개 이상,
성공률 80% 이상인 모델에서 정답률 → 성공당 총토큰 → 성공당 총시간 순이다.
실패 실행의 사용량도 합산한다. 표본이 부족하면 기존 선택을 유지한다.
이 수치는 검증 전 시작 설정이며 모델의 자기 확신으로 대체하지 않는다.

## 평가와 채택

- 개발 문제와 처음 보는 holdout 문제를 나눈다. 과거에 본 문제는 holdout에 등록하지 않는다.
- 선택 규칙은 dev 결과만 사용한다. 개발에 사용한 문제 ID와 holdout이 겹치면 거부한다.
- 미리 고정한 전체 문제·반복 목록이 필요하다. 양쪽에서 실패를 똑같이 빼도 채택하지 않는다.
- 입력·반복·예산을 맞춘다. 이미 풀던 holdout 문제를 못 풀게 되면 회귀로 판단한다.
- 토큰·시간 중 하나가 10% 이상 좋아지거나 정답 수가 늘고, 다른 지표가 5% 넘게 나빠지지 않아야
  `ELIGIBLE`이다. 예산 초과·누락 usage·확인되지 않은 정답은 보류한다.
- holdout 결과를 본 뒤에는 새 변경의 개발 자료로 취급하고 새 holdout을 마련한다. 영구 노출 이력
  관리 서버는 아직 없으므로 반복 평가의 노출 여부는 운영자가 보존해야 한다.
- 판정 파일은 사용자 제공 증거의 연결을 확인한다. 플랫폼 서버 발급 여부를 독립 인증하지 않는다.
- 채택 가능 판정과 활성 정책 변경은 구분한다. 현재 도구는 활성 정책을 덮어쓰지 않는다.

난도 상승은 분야마다 판단한다. 동일 정책으로 평가한 드림핵 holdout 5개 이상,
성공률 80% 이상, 사용량 확인·예산 준수를 충족하면 다음 난도 후보를 표시한다.
실제 최고 난도와 제공 문제는 실행 시점의 플랫폼 메타데이터로 확인한다.

## 구독 사용량과 한계

별도 API 키 없이 `forced_login_method=chatgpt`로 실행하도록 작성했다.
[Codex 비대화형 실행 문서](https://learn.chatgpt.com/docs/non-interactive-mode)의 `turn.completed.usage`에서
입력·캐시 입력·출력 토큰을 읽는다. 캐시 입력은 입력의 부분집합이고 추론 토큰을 출력에 다시 더하지 않는다.
usage가 없으면 미확인으로 기록하고 다음 호출을 멈춘다. 실제 서버 모델 ID가 반환되지 않으면 요청 ID만 확인됐다고 남긴다.
구독 토큰을 API 요금으로 환산하지 않는다. 구독 잔여 한도·리셋·처리량은 별도 지표다.
접근 오류와 한도 오류는 원시 이벤트를 보존하며 문자열 추측으로 원인을 확정하지 않는다.

기본 한도는 캠페인 6개 실행, 문제당 3회 호출·180초·24,000토큰, 캠페인 60,000토큰이다.
이는 연결 확인용 소규모 설정이라 모델 2개 × dev 5문제의 평가를 한 번에 끝낼 수 없다.
충분한 비교 평가 묶음은 시작 전에 별도 예산으로 고정해야 한다.
시간은 프로세스 제한을 적용하고 토큰은 호출 사이에 확인한다. 한 번의 호출에서 한도를 넘을 수 있다.
엄격한 호출 중 토큰 차단이라고 부르지 않는다. 미실행 문제는 별도로 남긴다.

호출은 임시 작업공간과 read-only 설정을 사용하며 셸·앱·플러그인·기억·훅·서브에이전트를 비활성화한다.
정답·평가표·과거 풀이를 모델 입력에 넣지 않는다. 이 설정은 OS 격리 인증이 아니고 실제 CLI 동작도
아직 검증하지 않았다. 예상 밖 도구 이벤트가 관측되면 실패로 남긴다. 문제 프로그램 실행 기능은 없다.

## 향후 시작할 때의 사용법

실제 manifest·판정·원시 이벤트는 Git에서 제외된 `ctf-harness/runs/`에 둔다.
새 문제는 기존 절차대로 설명과 질문을 저장하고 선택한 파일만 case에 가져온다.
빈 `campaign.example.json`의 `cases`에 다음 항목으로 실제 사례를 등록한다.

```json
{
  "case_name": "existing-english-case-name",
  "problem_id": "actual-problem-id",
  "source_url": "https://dreamhack.io/wargame/challenges/actual-id/",
  "level": 0,
  "focus": "auth",
  "split": "dev",
  "exposure": "unseen"
}
```

아래 PowerShell은 저장소 루트 기준이다. `<파일>` 표기는 실제 경로로 바꾼다.

```powershell
$ctfPython = '.\ctf-harness\.venv\Scripts\python.exe'
# 모델을 호출하지 않는 준비
& $ctfPython .\ctf-harness\campaign.py freeze <manifest.json> --output <frozen.json>
& $ctfPython .\ctf-harness\campaign.py plan <frozen.json> --mode compare --split dev
# 향후 시작하기로 했을 때만 --execute를 붙인다. 이번에는 실행하지 않았다.
& $ctfPython .\ctf-harness\campaign.py run <frozen.json> --mode compare --split dev --execute --output <새 실행 폴더>
# 판정 증거가 연결된 결과로 오프라인 개선 후보·holdout 계획 생성
& $ctfPython .\ctf-harness\campaign.py report <graded-1.json> <graded-2.json>
& $ctfPython .\ctf-harness\campaign.py cycle <frozen.json> <graded-1.json> <graded-2.json> --output <cycle.json>
```

`cycle`의 `candidate_policy`를 별도 JSON으로 저장해 `--policy`로 지정한다.
baseline/candidate 모두 `--mode route --split holdout`으로 평가한다.
`compare --baseline ... --candidate ... --candidate-policy ...`는 채택 가능 여부,
`curriculum`은 분야별 다음 난도 후보를 반환한다. active 정책은 자동 변경하지 않는다.

`grade RESULT RECEIPT EVIDENCE --output NEW_RESULT`의 RECEIPT에는 `run_id`, `problem_id`,
후보 UTF-8 바이트의 `candidate_sha256`, `source=user_supplied_platform_receipt`,
`outcome=accepted/rejected`, 증거 파일의 `evidence_sha256`를 넣는다.
증거가 없을 때에는 UNVERIFIED를 유지한다.

## 다음 연결 순서

1. 시작 승인 후 최소 호출로 모델별 CLI 설정·응답·usage·접근 여부 확인.
2. 웹 0단계의 실제 자료/인스턴스와 재현 요청·응답·플랫폼 판정 연결.
3. dev 기록에서 관련 코드 탐색, 브라우저 상태, 계산 검산 등 부족한 점 하나 선정.
4. [보안 도구 조사](SECURITY-TOOLS-RESEARCH.md)의 작은 어댑터 하나 연결.
5. 별도 브랜치 변경 → 검사 → 새 holdout 비교 → 회귀 확인 → 버전 채택 연결.
6. 확인된 분야부터 난도를 올리고 다른 분야의 실행 어댑터 확대.

정기 조사와 무기한 자동 실행은 활성화하지 않았다. 제한된 묶음으로 진행하고 정체 이유를 기록한다.

## 이번 검증

기존 테스트를 포함한 81개가 통과했다. 난도 상승의 전체 평가 묶음 확인을 보강한 뒤 신규 22개를
다시 실행해 통과를 확인했다. 실제 stdio MCP 17개 도구 연결과 의존성 lock 검사도 통과했다.
CLI의 plan 및 `--execute` 없는 run은 빈 문제 목록에서 호출 0회를 반환했다.
모델 호출 대역을 사용한 합성 검증이며 Codex 실호출·드림핵 풀이 성능·Daybreak 접근 확인은 아니다.
