# GitHub에서 추가한 CTF 분석 노하우

2026-09-15에 **외부 저장소 3곳에서 9개 스킬 묶음·참고 파일 20개**를 추가했다.
각 스킬의 진입 문서는 현재 하네스에 맞게 작성하고, 참고 파일에는 원문에서 선별한
절과 예시 코드를 실제로 복사·수정했다. 링크 목록만 저장한 것은 아니다.

## 설치된 스킬

| 스킬 | 주로 도움이 되는 입력·질문 | 가져온 지식 | 원출처 |
|---|---|---|---|
| [ctf-file-formats](../.agents/skills/ctf-file-formats/SKILL.md) | 이미지·오디오·Office·PDF | 매직, bit-plane, 스펙트로그램, 매크로 소스/p-code, PDF 스트림 | NUS Greyhats |
| [ctf-pcap-context](../.agents/skills/ctf-pcap-context/SKILL.md) | 제공된 패킷 캡처 | 프로토콜 계층에서 분기, 선택한 객체 추출, 재조립의 한계 | NUS Greyhats |
| [ctf-disk-context](../.agents/skills/ctf-disk-context/SKILL.md) | 디스크 이미지·삭제 파일·타임라인 | inode 복구, 파일시스템 문맥, 섹터/바이트/블록 계산 | NUS Greyhats |
| [ctf-memory-context](../.agents/skills/ctf-memory-context/SKILL.md) | 전체 메모리 이미지 | OS별 플러그인 구분, 프로세스·모듈 메타데이터, 심볼 일치 | NUS Greyhats |
| [ctf-apk-context](../.agents/skills/ctf-apk-context/SKILL.md) | APK·DEX·native 라이브러리 | apktool/jadx 역할, assets 분기, ABI와 JNI 연결 | NUS Greyhats |
| [ctf-symbolic-math](../.agents/skills/ctf-symbolic-math/SKILL.md) | 정확한 수식·행렬·정수론·조합 문제 | linsolve, rank/nullspace, 고유값, 조합·다항식 API | K-Dense |
| [ctf-graph-analysis](../.agents/skills/ctf-graph-analysis/SKILL.md) | 미로·의존 그래프·matching·flow | 그래프 종류, 방향/가중치, 경로·연결성·DAG, JSON/CSV | K-Dense |
| [ctf-ml-evaluation](../.agents/skills/ctf-ml-evaluation/SKILL.md) | 표 데이터·ML 평가 | 그룹/시간 분할, 지표, 전처리와 Pipeline | K-Dense |
| [ctf-property-checks](../.agents/skills/ctf-property-checks/SKILL.md) | 직접 작성한 변환·계산 코드 검산 | 왕복·멱등성·불변량, 생성 범위, 축소된 반례, 잘못된 속성 구분 | Trail of Bits |

기존 `ctf-local-analysis`가 관련 분야의 새 스킬로 안내한다. 모든 참고 파일을 한꺼번에
읽지 않는다. 기존 로컬 스킬 3개를 포함하면 프로젝트 스킬은 총 12개다.

예시 요청:

> 제공한 문제에 ctf-local-analysis를 적용하고 관련 GitHub 확장 스킬도 사용해줘.
> 현재 파일과 기존 근거부터 읽고, 가설과 확인 결과를 구분해서 기록해줘.

## 원문 그대로 적용하지 않은 부분

| 원문에서 발견한 문제·적용 한계 | 적용한 보정 |
|---|---|
| PNG 높이를 압축 파일 크기/폭으로 추정, 무제한 높이 탐색 | IHDR/CRC/해제 구조의 일치로 판단; 무제한 탐색 제외 |
| 디스크 오프셋 식에 섹터와 블록 단위가 혼재 | `(N-P*S)//B`, 나머지와 경계 확인 |
| 파티션 표 실패를 곧바로 offset=0으로 처리 | 지원 형식·손상·단일 파일시스템 가능성을 구분 |
| 삭제 파일은 행 처음의 별표라는 가정 | `fls -d`로 삭제 항목 선택 |
| 모든 native 메서드가 `Java_*` export를 가진다는 설명 | `RegisterNatives` 명시적 등록도 확인 |
| 같은 ABI의 첫 .so 자동 선택, 출력 강제 덮어쓰기 | 실제 로드되는 라이브러리 선택, 새 출력 경로 사용 |
| SymPy의 없는 invertibility API·비유일 선형계 예제 | determinant의 zero 판정·`linsolve`와 자유변수 확인 |
| 최대 가중치 matching을 최대 cardinality로 설명 | 목적을 분리하고 `maxcardinality=True` 조건 명시 |
| ColumnTransformer만으로 교차검증 누출을 막는다는 설명 | fold 내부에서 Pipeline을 fit할 때만 해당 누출을 방지 |
| 전부 버린 Hypothesis 입력을 PASS처럼 설명 | 실제 health check/Unsatisfiable 오류를 확인하도록 수정 |

디스크 단위와 JNI 보정은 [TSK 공식 문서](https://www.sleuthkit.org/sleuthkit/man/mmls.html),
[Android JNI 문서](https://developer.android.com/ndk/guides/jni-tips)로 확인했다.
보정과 원문 선별 범위는 각 스킬의 `NOTICE.txt`에도 남긴다.

## 지침과 실행 도구의 상태

SymPy에 더해 **NetworkX, Hypothesis, scikit-learn, Capstone, PyCryptodome,
Androguard, Volatility 3, oletools**를 프로젝트 환경에 추가했다. NumPy·SciPy 등 전이
의존성도 `uv.lock`에 고정한다. 전역 Python은 변경하지 않는다. 기본
`uv sync --locked --project .\ctf-harness`에 필요한 그룹이 포함된다.

Volatility 3와 oletools의 프로젝트 CLI는 가상환경에서 확인할 수 있다. tshark·TSK·
apktool·jadx·zsteg·SoX 등 별도 CLI는 이 작업에서 설치하지 않았다. 스킬에 사용 지침이
있다고 해당 도구가 실행 준비된 것은 아니다. 실제 PATH·프로젝트 가상환경 점검과
라이브러리 버전은 [github-knowledge-status.json](github-knowledge-status.json)을 확인한다.

추가 합성 검사 14개는 PNG CRC/압축 크기, 디스크 단위, SymPy 선형계,
그래프의 방향·목적 함수·직렬화, 그룹/시간 분할, fold별 전처리, Unicode 속성과
잘못된 생성 범위의 실패를 확인한다. 전문 포렌식 CLI 실행이나 실전 대회 정답률은
이 검사에 포함되지 않는다. 전체 원문의 모든 예시 코드를 검증한 것도 아니다.

```powershell
.\ctf-harness\.venv\Scripts\python.exe -X utf8 -m pytest -q .\ctf-harness\tests\test_knowledge_expansion.py --junitxml=.\ctf-harness\runs\github-knowledge-tests.xml
.\ctf-harness\.venv\Scripts\python.exe -X utf8 .\ctf-harness\github_knowledge.py verify
```

## 출처·고정 버전·라이선스

| 저장소 | 고정 커밋 | 편입한 자료의 라이선스 |
|---|---|---|
| [NUSGreyhats/ctf-agent-workstation](https://github.com/NUSGreyhats/ctf-agent-workstation/tree/129a7902b0241c20469f21ea544b6973d995556b) | `129a7902b0241c20469f21ea544b6973d995556b` | GPL-3.0 |
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills/tree/330c8e764435a731eff571e3efdda70b363d0792) | `330c8e764435a731eff571e3efdda70b363d0792` | MIT |
| [trailofbits/skills](https://github.com/trailofbits/skills/tree/027bc47a69a276c340717bafdc3708263094b9a4/plugins/property-based-testing) | `027bc47a69a276c340717bafdc3708263094b9a4` | CC-BY-SA-4.0 |

[github-knowledge.selection.json](github-knowledge.selection.json)은 선별한 파일·절·수정 이유,
[github-knowledge.lock.json](github-knowledge.lock.json)은 원문과 설치 파일의 SHA-256을
기록한다. 각 스킬 폴더의 `LICENSE`와 `NOTICE.txt`를 함께 보존한다. 각 구성요소의
라이선스가 저장소의 다른 파일 전체에 적용된다고 표시하지 않는다.

`github_knowledge.py seal`은 최초 출처 고정용이다. 기존 lock을 자동 갱신하지 않는다.
이후 무결성 확인에는 네트워크를 사용하지 않는 `verify`를 사용한다.

## 조사했지만 편입하지 않은 자료

- `G36maid/ctf-arsenal`: 스킬에 적용되는 명확한 최상위 라이선스를 확인하지 못함.
- `ctf-wiki/ctf-wiki`: CC-BY-NC-SA-4.0 자료로, 재사용 묶음에는 복사하지 않고 참고로 남김.
- `ljagiello/ctf-skills`: 전체 모음의 익스플로잇·원격 공격 절차를 설치하지 않음.
- Trail of Bits의 dimensional-analysis, Burp project parser: 별도 workflow/runtime 의존성이 있어 이번 묶음에 미설치.

계정 접근, 원격 공격 루프, 자격증명 수집, 자동 제출 엔진은 이번 추가 범위에 포함하지 않는다.
