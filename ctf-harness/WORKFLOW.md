# 분야를 지정해서 풀기

“분야는 웹, 세부 유형은 auth야. 지정한 파일로 사례를 만들고 전용 하네스를 준비해줘”처럼
요청한다. 기존 사례를 먼저 확인하고 선택한 파일만 가져온다. MCP 도구 변경은 새 대화에서
인식된다. 현재 대화에서는 CLI도 사용할 수 있다.

| 분야 | focus |
|---|---|
| web | source, browser, auth, protocol |
| binary / pwn | triage, stack, heap, format |
| reverse / 리버싱 | native, apk, vm |
| crypto | triage, number-theory, symmetric, lattice |
| forensics | file, pcap, disk, memory |
| misc | triage, encoding, graph, constraints |
| osint | provenance |
| cloud | iam |
| blockchain | contract |
| ai / ai-ml | ml, prompt |

`auto`는 기본 유형을 선택한다. PCAP·APK는 보조 신호로 쓰며 사용자 분야를 바꾸지 않는다.
전체 목록은 `lab.py profiles`로 확인한다.

## 시작과 재개

PowerShell에서 저장소 루트를 기준으로 실행한다. 같은 사례가 있으면 status부터 확인한다.

```powershell
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py new demo-auth --category 웹
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py brief demo-auth "제공된 소스 문제 설명" "객체 접근 권한을 어디에서 검사하는가?"
# 선택한 실제 파일을 import한 뒤 진행한다.
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py plan demo-auth --focus auth
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py prepare demo-auth --focus auth --context-chars 8000 --max-attempts 12 --max-tokens 24000 --max-seconds 900
```

반환된 `session`, `revision`, `context.text`를 사용한다. 전체 자료를 다시 읽지 않고
선택한 절차·최근 시도·다음 질문과 근거 ID로 이어간다. 필요한 소스는 구간만 읽는다.
아래 ID는 반환된 실제 값으로 바꾼다.

```powershell
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py text demo-auth ARTIFACT_ID --start-line 20 --max-lines 60 --max-chars 4000
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py resume demo-auth SESSION_ID
```

시도는 `map → hypothesize → check → verify` 순서이며 검사 후 가설로 돌아갈 수 있다.
첫 기록의 예시는 실제 SESSION_ID·현재 revision·존재하는 EVIDENCE_ID와 관찰로 바꾼다.

```powershell
.\ctf-harness\.venv\Scripts\python.exe .\ctf-harness\lab.py step demo-auth SESSION_ID --revision 0 --phase map --action "객체 조회 함수의 입력과 권한 분기 확인" --hypothesis "소유자 검사가 조회 전에 있다" --expectation "현재 사용자와 소유자를 비교하는 분기가 있다" --observation "직접 읽은 소스 결과를 적는다" --outcome PROGRESS --next-question "다른 조회 경로도 같은 검사를 하는가?" --evidence EVIDENCE_ID
```

`--tokens` 생략은 미확인이다. 측정하지 않고 0을 넣지 않는다.
예시 문장을 실행 사실로 복사하지 않는다. `VERIFIED_LOCAL`도 독립 플랫폼 판정이 아니다.

## MCP 대응과 기록

`case_create → case_brief_add → artifact_import → analysis_plan → harness_prepare`로 시작한다.
`artifact_text`/`artifact_inspect`와 필요한 검사를 한 뒤 `harness_record`에 남긴다.
`harness_resume`은 상태·최근 근거·다음 질문을 반환한다.

예상 결과를 검사 전에 기록하려면 `observation_add(status=HYPOTHESIS)`를 먼저 사용한다.
`harness_record`는 사후 기록 API이므로 예상 결과가 사전 작성됐다는 것을 자체 증명하지 않는다.
`PROGRESS`·`VERIFIED_LOCAL`에는 사례에 존재하는 근거가 필요하다. 기록은 새 ID로 추가되고
`report_write`가 세션·시도·소스 발췌를 연결한다.

종료·재검토·입력 변경 시 기존 세션을 보존하고 새 세션을 준비한다. 동시 갱신이나 stale revision
오류에는 먼저 resume한다. 중단으로 `work/workflow-SESSION_ID.lock`이 남으면 소유 프로세스의
종료를 확인한 뒤 그 파일만 정리한다. OS 샌드박스나 영구 잠금 서비스가 아니다.

[조사·적용 범위와 계측 한계](../docs/UPGRADE-2026-10-19.md)를 함께 확인한다.
