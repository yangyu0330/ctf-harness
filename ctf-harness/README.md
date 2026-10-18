# Codex 로컬 CTF 분석 하네스

**v0.3:** [Codex 구독 평가·개선 루프](../docs/CONTINUOUS-EVALUATION.md)와
[보안 도구 추가 조사](../docs/SECURITY-TOOLS-RESEARCH.md)를 준비했다.
`campaign.py`의 plan/cycle은 오프라인이며 run은 `--execute`를 명시해야 모델을 호출한다.
실제 모델 호출·드림핵 평가는 아직 실행하지 않았다.

이 폴더는 한 사람이 여러 분야의 **제공된 문제 자료를 분석하고 근거를 보존**하기 위한 작업 환경입니다. Codex 프로젝트 스킬, 로컬 MCP, 분석용 Python 환경, Playwright CLI, 실행 메타데이터 훅을 연결합니다. 원격 자동 공격이나 자동 제출 기능은 포함하지 않습니다.

**v0.2:** 분야 10개·세부 유형 28개의 전용 계약, 선택 문맥, 소스 발췌,
시도별 근거·예산·재개를 추가했습니다. [분야별 사용법](WORKFLOW.md),
[조사와 적용 범위](../docs/UPGRADE-2026-10-19.md)를 확인하세요.

## 바로 시작

Codex에서 이 저장소를 신뢰된 프로젝트로 열고 새 작업을 시작하면 `.codex/config.toml`의 `ctf_local` MCP와 `.agents/skills/`의 스킬을 발견할 수 있습니다. 이미 열린 작업의 도구 목록에는 즉시 반영되지 않을 수 있습니다. 현재 작업에서는 아래 CLI도 사용할 수 있습니다.

예시 요청:

> ctf-local-analysis 스킬로 새 문제를 분석해줘. 문제 이름은 sample-reverse이고, 분야는 reverse야. 내가 지정한 파일을 가져와서 구조를 확인하고 관찰과 가설을 구분해 기록해줘.

PowerShell, **저장소 루트** 기준:

```powershell
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py doctor
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py list
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py new sample-reverse --category reverse
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py brief sample-reverse "문제 설명" "구체적으로 확인할 질문"
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py import sample-reverse .\ctf-harness\fixtures\hello.txt
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py plan sample-reverse
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py status sample-reverse
```

`import`가 반환한 `artifact` 값을 사용합니다. 다음의 `ARTIFACT_ID`는 실제 반환값으로 바꿉니다.

```powershell
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py inspect sample-reverse ARTIFACT_ID --kind auto
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py report sample-reverse
```

`sample-reverse`가 이미 있으면 새로 만들지 말고 `status`로 이어갑니다. 기존 자료는 옮기거나 수정하지 않습니다. 가져오기 경로는 이 저장소 내부로 제한됩니다. 다른 위치의 첨부는 사용자가 선택한 파일만 먼저 이 저장소에 복사하세요.

## 분야별 지원 범위

| 분야 | 설치한 로컬 지원 | 추가 전문 도구 |
|---|---|---|
| 리버싱·바이너리 | ELF/PE 헤더·섹션, DWARF 문맥, Capstone 진입점 디스어셈블, 문자열/해시 | Ghidra·IDA·GDB 연결은 미구성 |
| 암호·수학 | SymPy·Z3 라이브러리, 입력과 검산을 기록하는 정수 선형식 MCP | SageMath 미구성 |
| 포렌식 | ZIP·APK, 이미지·PDF·Office 메타데이터, PCAP 프로토콜 통계, Volatility 3, TSK | 메모리 심볼은 이미지별 확인, tshark는 미구성 |
| 웹 | 저장된 HAR 요약, 격리된 프로필을 쓰는 로컬 Playwright CLI | 원격 탐색·공격 루프 없음 |
| Misc | 파일 유형, 엔트로피, 제한된 문자열, Python 자료 처리 | 구체적 입력에 따라 도구 선택 |
| OSINT·Cloud·Blockchain·AI | 문서·소스 분석, scikit-learn의 로컬 평가·전처리, 근거 기록 | 계정·체인 연결과 사전학습 모델 실행 환경 미구성 |

카테고리 이름을 지원하는 것과 해당 분야의 모든 문제를 풀 수 있는 것은 다릅니다. 실제 설치·점검 결과는 [setup-status.json](setup-status.json)에 기록합니다.

## 분야별 풀이 판단 지침

[`ctf-local-analysis` 스킬](../.agents/skills/ctf-local-analysis/SKILL.md)에 **공통 사고 절차와 10개 분야의 로컬 분석 지침**을 연결했습니다. 새 문제에서는 공통 절차와 해당 분야 문서만 읽도록 `AGENTS.md`에도 연결했습니다. 먼저 [공통 판단 순서](../.agents/skills/ctf-local-analysis/references/workflow.md)를 보면 전체 사용법을 알 수 있습니다.

| 분야 | 보강한 판단 내용 |
|---|---|
| [리버싱](../.agents/skills/ctf-local-analysis/references/reverse.md) | 필요한 값의 흐름, 타입 추정, 폭·부호·연산 순서, 역변환의 정방향 검산 |
| [바이너리](../.agents/skills/ctf-local-analysis/references/binary.md) | 파일·ABI·런타임 문맥, RVA와 파일 위치, 동일 빌드 확인 |
| [암호·수학](../.agents/skills/ctf-local-analysis/references/crypto.md) | 정수/비트벡터/분수 모델 선택, 정의역, 역원, 후보 검산과 유일성 |
| [포렌식](../.agents/skills/ctf-local-analysis/references/forensics.md) | 컨테이너 층, 메타데이터와 실제 내용, 패킷 재조립 한계, 시간·심볼 일치 |
| [웹](../.agents/skills/ctf-local-analysis/references/web.md) | 소스·HAR·DOM의 증거 구분, 상태 순서, 생략된 정보의 불확실성 |
| [Misc](../.agents/skills/ctf-local-analysis/references/misc.md) | 변환 후보의 근거, 손실 없는 바이트 처리, 레코드·단위·구조 검산 |
| [Cloud·Blockchain·AI·OSINT](../.agents/skills/ctf-local-analysis/references/specialties.md) | 선언과 실효 상태, 정수 단위와 반올림, 라벨·데이터 분할, 출처 독립성 |

공통 지침에는 첫 관찰, 경쟁 가설, 서로 다른 예상 결과, 가장 작은 확인, 막혔을 때 재검토, 문제 전환과 재개 기록을 넣었습니다. 공식 문서 12개에서 의미를 확인하고 이 작업공간에 맞게 작성했습니다. [출처와 적용 범위](../.agents/skills/ctf-local-analysis/references/sources.md)

[합성 예제 14개](../.agents/skills/ctf-local-analysis/references/worked-examples.md)는 잘못된 해석이 실제로 다른 결과를 만든다는 것을 실행 가능한 코드로 보여줍니다. 예제 결과와 문서 연결 검사는 [knowledge-status.json](knowledge-status.json)에, 실행별 상세 근거와 해시는 `runs/knowledge-examples-*.json`에 기록됩니다. 기존 MCP/브라우저 검증과는 별도 기록입니다.

```powershell
.\ctf-harness\.venv\Scripts\python.exe -X utf8 .\ctf-harness\knowledge_examples.py
```

다음처럼 요청하면 됩니다.

> 이 문제에 ctf-local-analysis를 적용해줘. 기존 근거를 먼저 확인하고 관련 분야 지침을 읽어, 관찰 → 가설 → 구분 검사 → 검산 순서로 분석해줘. 막힌 이유와 다음 한 단계도 남겨줘.

이 지침과 합성 예제는 직접 작성한 자료입니다. 외부 전문 풀이 엔진 전체, 익스플로잇 절차, 원격 공격 자동화는 포함하지 않습니다. 예제 통과는 계산과 예시의 확인이며 **Codex의 실제 대회 정답률 개선은 아직 평가하지 않았습니다.**

## GitHub에서 추가한 전문 지침

외부 저장소 **3곳의 스킬 9개와 선별한 참고 파일 20개**를 추가했습니다.
NUS Greyhats의 파일·PCAP·디스크·메모리·APK 지침, K-Dense의 SymPy·NetworkX·ML 평가,
Trail of Bits의 속성 기반 검산을 현재 사례 폴더와 도구 환경에 연결했습니다.
기존 3개와 합쳐 프로젝트 스킬은 총 12개입니다.

원문에서 확인한 단위·JNI·행렬·matching·평가 관련 오류와 적용 조건을 보정했습니다.
NetworkX·Hypothesis·scikit-learn은 설치했고, 전문 포렌식 CLI는 사용 지침과 실제
실행 상태를 구분해 기록합니다. [추가 목록·사용법·보정 내용](GITHUB_KNOWLEDGE.md),
[검증 상태](github-knowledge-status.json), [출처와 해시](github-knowledge.lock.json).

TSK 4.15.0, JADX 1.5.6, Apktool 3.0.3은 프로젝트 내부에 고정 버전으로 설치하며
다운로드 SHA-256과 필요한 명령을 검증합니다. [설치 고정값](portable-tools.lock.json),
[설치 결과](portable-tools-status.json), [명령 실행 점검](toolchain-status.json).

## 문제 폴더

```text
cases/<name>/
  case.json        분야, 생성 시각, 로컬 자료 범위
  brief.md         사용자가 제공한 문제 설명과 확인할 질문
  originals/       SHA-256 이름의 원본 사본
  work/            직접 작성한 분석·계산 파일
  evidence/        가져오기·분석·계산·관찰 기록
  reports/         덮어쓰지 않고 새로 만든 Markdown 보고서
```

분석할 때 원본 사본의 해시를 다시 확인합니다. 기록은 새 ID로 저장합니다. `cases/`와 `runs/`는 이 폴더의 `.gitignore`에 포함됩니다. 해시 검사는 입력 변경을 찾는 기능이며, 파일시스템 자체의 변경 불가능성을 보장하지 않습니다.

## MCP 도구

| 도구 | 하는 일 |
|---|---|
| `environment_status` | Python 의존성과 명령의 PATH 등록 상태 |
| `case_list`, `case_create`, `case_status` | 문제 생성·조회·재개 |
| `case_brief_add`, `analysis_plan` | 문제 설명·구체적 질문 기록, 분야별 스킬·파서·의존성 선택 |
| `artifact_import` | 명시한 로컬 파일 복사·해시·원본 위치 기록 |
| `artifact_inspect` | 고정된 정적 분석기 실행과 성공/실패 기록 |
| `artifact_compare` | 두 원본의 해시·크기·첫 차이 위치 비교 |
| `artifact_text` | UTF-8 소스의 행 번호·잘림·해시를 보존한 제한 발췌 |
| `harness_prepare`, `harness_record`, `harness_resume` | 분야별 계약·문맥, 시도 기록·예산·재개 |
| `integer_linear_solve` | 작은 정수 선형식 풀이, 입력·도메인·검산 기록 |
| `observation_add`, `evidence_read` | 근거를 연결한 관찰·가설 및 원본 기록 조회 |
| `report_write` | 기존 보고서를 보존하며 새 보고서 작성 |

총 17개 MCP 도구를 제공합니다. `analysis_plan`은 사례 분야와 가져온 파일 형식을 바탕으로 현재 설치된 스킬·파서·전문 도구 상태를 근거로 남깁니다. 수학 MCP는 변수 12개·조건 64개, 변수 범위 -1,000,000~1,000,000, Z3 시간 제한 1초입니다. SAT는 한 모델을 뜻하며 유일성은 검사하지 않습니다. 일반 수학 계산에는 가상환경의 SymPy/Z3를 사용할 수 있습니다.

## 외부 프로젝트 활용

- **실제 적용:** Trail of Bits `dwarf-expert`를 고정 커밋에서 가져와 `ctf-dwarf-context`로 설치. 이름과 호스트 전용 메타데이터만 조정했으며 본문, 라이선스, 출처와 해시를 보존했습니다. [sources.lock.json](sources.lock.json), 해당 스킬의 `NOTICE.txt`와 `LICENSE` 참조.
- **실제 설치:** Microsoft Playwright CLI `0.1.19`를 이 프로젝트의 `browser/`에 설치. 전이 의존성은 `package-lock.json`으로 고정했습니다. 로컬 브라우저 스킬은 이 저장소에서 작성했습니다.
- **실제 설치:** Z3, SymPy, Capstone, PyCryptodome, Androguard, Volatility 3, oletools와 ELF/PE·파일 분석 라이브러리. Python의 전체 의존성은 `uv.lock`으로 고정했습니다.
- **설계 참고:** Trail of Bits `codex-config`의 실행 전후 훅 구분, `audit-context-building`의 근거 중심 코드 이해. 여기의 훅·분석 MCP 구현은 새 코드입니다. 현재 upstream audit 스킬은 별도 workflow/agent 의존성이 있어 단독 복사하지 않았습니다.
- **참고만 하고 미설치:** `ctf-skills`, `ctf-codex-toolkit`, BoxPwnr, NYU agents, Cybench/Inspect, Ghidra/IDA/GDB MCP, CyberChef-MCP, DFIR-MCP. 이들의 엔진이 설치됐다고 가정하지 마세요.

## 훅과 검증 상태

프로젝트의 PostToolUse 훅은 `ctf_local` 도구 이름·시각·세션 해시만 기록합니다. 명령 인자, 도구 응답, 전체 대화, 인증 자료를 복사하지 않습니다. 이는 호출 메타데이터이며 도구 결과의 성공 증명이 아닙니다. 실제 근거는 `evidence/`에 남습니다.

새 훅에는 Codex 자체의 신뢰 등록 절차가 적용됩니다. CLI의 `/hooks`에서 정확한 훅 정의를 검토하고 신뢰하기 전에는 건너뛸 수 있습니다. 이 설치는 신뢰 저장소를 수정하거나 해당 절차를 우회하지 않았습니다. 훅이 비활성 상태여도 MCP의 근거 파일 기록은 작동합니다. [공식 훅 문서](https://learn.chatgpt.com/docs/hooks#review-and-trust-hooks)

검증된 결과는 분석·계산·브라우저의 **로컬 합성 예제**에 한정됩니다. 대회 정답률, 원격 결과, 플랫폼 제출은 확인하지 않았습니다. 메타데이터 훅은 단위 검사와 구성 읽기를 확인했으며 실제 Codex 이벤트 수신은 새 작업에서 확인해야 합니다.

입력 가져오기는 512 MiB, 기본 정적 분석은 32 MiB와 30초로 제한합니다. 문자열/ZIP/HAR는 최대 100개, PCAP은 최대 10,000패킷의 요약을 반환합니다. PCAP의 `truncated`가 true이면 전체 캡처의 통계가 아닙니다. 파서 작업 프로세스와 브라우저의 origin 설정은 OS 보안 샌드박스를 대신하지 않습니다.

## 재설치·점검

```powershell
uv sync --locked --project .\ctf-harness
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\configure.py
.\ctf-harness\.venv\Scripts\python.exe -m pytest -q .\ctf-harness\tests
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\smoke_mcp.py
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\verify_toolchain.py
npm.cmd ci --prefix .\ctf-harness\browser --ignore-scripts --no-audit --no-fund
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\browser\smoke_browser.py
```

브라우저 점검은 설치된 Edge와 비어 있는 로컬 포트 8765가 필요합니다. 테스트가 만든 브라우저 세션과 HTTP 서버는 종료됩니다. MCP 테스트가 생성한 `demo-*` 사례는 합성 예제로 남겨 사용법을 살펴볼 수 있습니다.

`configure.py`는 이 컴퓨터의 절대 경로를 사용합니다. 저장소를 이동한 경우 기존 프로젝트 `.codex/config.toml`과 새 경로를 비교해 수정해야 합니다. 다른 내용이 있는 설정을 자동 덮어쓰지 않습니다. 사용자 전역 Codex 설정은 수정하지 않습니다.
