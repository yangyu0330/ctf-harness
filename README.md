# CTF Harness

> **English Overview**
>
> **CTF Harness** is an evidence-based AI agent harness for competitive security (CTF) problem solving and continuous evaluation. It combines **17 local MCP tools**, domain-specific static parsers and agent skills (covering 10 security categories and 28 sub-types including Web, Reversing, APK, DWARF, Disk, and Binary formats), structured hypothesis/evidence logging, token/time budget tracking, and offline model-routing evaluation campaigns.
>
> - **Stack:** Python (`uv`), MCP server/tools, modular `.agents/skills/` architecture, pytest verification suite

---

CTF 대회에서 우승을 노릴 수 있는 개인 하네스를 개발한다. Codex 구독을 이용해 여러 분야의
문제를 제한 시간·토큰 안에서 풀고, 별도의 연구 모드에서 평가·개선을 반복하는 것이 목표다.
현재는 로컬 분석·근거 기록과 초기 평가 코드가 준비되어 있으며 실제 대회 성능은 미측정이다.

전체 방향은 [개발 계획](docs/ROADMAP.md), 구성과 흐름은 [전체 설계](docs/DESIGN.md),
다른 프로젝트를 연결하는 방법은 [외부 기능 통합 계약](docs/ADAPTER-CONTRACT.md)에 정리했다.

## 현재 상태

| 구분 | 상태 |
|---|---|
| 문제별 파일 가져오기, SHA-256, 근거·가설·보고서 기록 | 구현 |
| 로컬 MCP 17개 도구, 분야별 스킬, 정적 파서 | 구현 |
| 분야 10개·세부 유형 28개, 선택 문맥·소스 발췌·시도 기록·재개 | v0.2 구현 |
| 기록된 시도의 횟수·usage 보고값·경과 시간 예산 | v0.2 구현; 호스트 호출은 차단하지 않음 |
| Python·브라우저 의존성 및 외부 자료 출처 고정 | 구현 |
| Codex 구독 캠페인·usage 파서·모델 비교·라우팅 후보·채택 판정 | v0.3 구현; 오프라인 검증, 실호출 미실행 |
| API 기반 모델 호출·요금 계측 | 현재 실행 경로에서 사용하지 않음 |
| 격리된 문제 실행 환경과 분야별 실행 어댑터 | 계획 |
| 드림핵 0단계부터의 실문제 성능 평가 | 미실행 |
| 공개 공격·취약점 분석 AI의 조사와 선별 도입 | 앞선 7개 및 추가 보안 도구 7개 조사; 새 엔진 설치·정기 자동화 미실행 |

현재 파서는 가져온 프로그램을 실행하지 않는다. 시간 제한이 있는 파서 프로세스는
OS 샌드박스가 아니다. 합성 테스트 통과는 실제 대회 정답률의 증명이 아니다.

## 설치와 기본 점검

Python 버전과 의존성은 `ctf-harness/.python-version`, `pyproject.toml`, `uv.lock`을 따른다.
아래는 Windows PowerShell에서 저장소 루트를 기준으로 실행한다. `uv`가 필요하다.

```powershell
uv sync --locked --project .\ctf-harness
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\configure.py
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py doctor
.\ctf-harness\.venv\Scripts\python.exe -m pytest -q .\ctf-harness\tests
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\smoke_mcp.py
```

`configure.py`는 이 복제본의 경로로 `.codex/config.toml`을 생성한다.
다른 설정이 이미 있으면 덮어쓰지 않으므로 차이를 검토해 병합한다.
사용자 전역 설정은 수정하지 않는다. Codex의 프로젝트 신뢰·훅 검토 절차를 따른다.

선택 브라우저 설치·점검, 전문 도구 설치 및 상세 사용법은
[하네스 안내](ctf-harness/README.md)를 따른다.
새 복제본에는 `.venv`, `node_modules`, 설치 도구 바이너리가 포함되지 않는다.

## 문제 분석

[AGENTS.md](AGENTS.md)와 [로컬 분석 스킬](.agents/skills/ctf-local-analysis/SKILL.md)을 따른다.
기존 사례를 먼저 확인하고, 선택한 문제 자료만 `ctf-harness/cases/<case-name>/`에 가져온다.
문제 설명·구체적 질문 → 분석 계획 → 관찰 → 경쟁 가설 → 구분 검사 → 검산 → 보고서 순으로 진행한다.

v0.2에서는 “웹/auth로 풀어줘”, “리버싱/apk로 분석해줘”처럼 분야를 지정한다.
[분야별 사용법](ctf-harness/WORKFLOW.md), [공개 프로젝트 조사와 적용](docs/UPGRADE-2026-10-19.md)을 참고한다.

v0.3의 [평가·개선 루프](docs/CONTINUOUS-EVALUATION.md)는 Codex 구독으로 실행하도록 준비했다.
기본 `plan`과 `cycle`은 오프라인이다. `run --execute`만 모델을 호출할 수 있으며 이번에는 호출하지 않았다.
초기 어댑터는 제공된 정적 소스 구간을 분석한다. 외부 실행 환경·자동 제출·코드 수정안의 자동 평가와
활성화는 후속 기능이다. [보안 도구 조사](docs/SECURITY-TOOLS-RESEARCH.md)도 참고한다.

## 저장소에 포함되는 것

- `ctf-harness/`: 직접 작성한 하네스, 합성 fixture·테스트, 의존성·출처 고정 파일.
- `.agents/skills/`: 분야별 지침과 선별한 외부 자료, 해당 라이선스·NOTICE.
- `docs/`: 개발 계획과 평가 설계.

문제 원본, 과거 풀이, 정답, 실행 기록, 로컬 설치 상태, 인증정보와 머신별 설정은 제외한다.
기존 작업공간의 파일은 로컬에 보존한다. 상세 안내의 `*-status.json` 링크는 해당 머신에서
생성하는 로컬 점검 파일이며 저장소에는 포함하지 않는다. 없으면 설치 상태를 가정하지 말고
`lab.py doctor`와 필요한 점검 명령으로 확인한다. 상태 집계 스크립트에는 작성 당시의
환경 기록이 남아 있으므로 새 머신의 결과와 구별한다.

## 개발과 평가

- [개발 계획](docs/ROADMAP.md): 우승을 목표로 한 단계별 산출물·완료 조건과 다음 작업.
- [전체 설계](docs/DESIGN.md): 대회·연구 모드, 분야별 하네스, 모델 선택, 검증·자체 개선.
- [외부 기능 통합 계약](docs/ADAPTER-CONTRACT.md): 다른 도구·에이전트의 연결·비교·채택·되돌리기.
- [국내외 개발·대회 후기 조사](docs/PRACTITIONER-RESEARCH-2026-10-19.md): 블로그·LinkedIn 10개 사례와 현재 설계의 검토, 다음 비교 실험 제안.
- [출처·작성자 검증 기록](docs/SOURCE-AUDIT-2026-10-19.md): 17개 출처의 정확 인용, 공개 경력·구현 연결, 검증 범위와 보존 원장.
- [현재 평가·개선 루프](docs/CONTINUOUS-EVALUATION.md): v0.3 구현 범위와 CLI 사용법.
- [드림핵 평가 설계](docs/BENCHMARK.md): 0단계부터의 재현 가능한 비교와 측정 항목.
- [기존 외부 자료 목록](ctf-harness/GITHUB_KNOWLEDGE.md).
- [출처와 라이선스](ctf-harness/THIRD_PARTY.md).

전체 저장소에 단일 오픈소스 라이선스를 새로 부여하지 않는다.
각 외부 구성요소의 LICENSE·NOTICE와 고정 출처를 보존한다.
