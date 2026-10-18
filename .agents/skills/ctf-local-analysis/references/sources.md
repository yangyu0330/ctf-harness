# 출처와 적용 범위

확인일: 2026-09-14. 아래 공식 자료에서 도구/형식의 의미를 확인했다. 분야별 판단 표,
가설 장부, 합성 예제와 통합 문서는 이 작업공간에서 작성한 것이다. 외부 CTF 풀이 모음이나
공격 엔진을 그대로 가져온 것으로 표현하지 않는다. 링크 문서는 이후 바뀔 수 있다.

| 실제 참고한 자료 | 이 지침에서 사용한 내용 |
|---|---|
| [Ghidra 공식 교육 자료](https://ghidra.re/ghidra_docs/GhidraClass/Beginner/Introduction_to_Ghidra_Student_Guide.html) | 디컴파일과 타입 정보, 값의 흐름 이해 |
| [Microsoft PE 형식](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format) | RVA·파일 위치·메모리 전용 꼬리의 구분 |
| [Z3 Bitvectors](https://microsoft.github.io/z3guide/docs/theories/Bitvectors/) | 고정 폭·부호별 연산 의미 |
| [SymPy 방정식 풀이](https://docs.sympy.org/latest/guides/solving/solve-equation-algebraically.html) | 정의역과 해 집합, 대입 |
| [Wireshark 재조립](https://www.wireshark.org/docs/wsug_html_chunked/ChAdvReassemblySection.html) | 패킷 경계와 애플리케이션 데이터의 차이 |
| [Volatility 심볼](https://volatility3.readthedocs.io/en/latest/symbol-tables.html) | OS 빌드와 심볼의 일치 |
| [MDN 쿠키](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies) | 응답 설정과 후속 요청 전송 구분 |
| [Python 3.13 struct](https://docs.python.org/3.13/library/struct.html) | 명시적 바이트 순서·크기·패딩 |
| [Python 3.13 datetime](https://docs.python.org/3.13/library/datetime.html) | 시간대가 있는 값과 없는 값의 차이 |
| [AWS IAM 평가 논리](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) | 선언 하나와 실효 권한의 차이 |
| [Solidity 자료형](https://docs.soliditylang.org/en/latest/types.html) | 정수 나눗셈과 버전별 산술 의미 |
| [scikit-learn 평가 함정](https://scikit-learn.org/stable/common_pitfalls.html) | 분할과 전처리 정보 누출 |

최초 설치한 외부 스킬은 Trail of Bits의 `dwarf-expert`를 조정한
`ctf-dwarf-context`다. 고정 커밋·원문/설치 해시·라이선스는
`ctf-harness/sources.lock.json`과 해당 스킬의 `NOTICE.txt`, `LICENSE`에 보존되어 있다.
`audit-context-building`은 코드 이해 방법의 설계 참고이며 전체 workflow/agent가
설치된 것은 아니다. 자세한 설치/참고 구분은 `ctf-harness/THIRD_PARTY.md`를 따른다.

2026-09-15 추가: NUS Greyhats·K-Dense·Trail of Bits에서 선별한 스킬 9개와 참고
파일 20개를 편입했다. [GitHub 확장](github-extensions.md)에서 분야별로 선택한다.
원문 경로·커밋·라이선스·수정 내용·해시는 `ctf-harness/github-knowledge.lock.json`과
각 구성요소의 NOTICE.txt에 보존한다. 기존에 직접 작성한 판단 지침과 구분한다.

공식 문서 확인은 Ghidra·Volatility·모델 런타임 등의 설치나 실행 확인을 뜻하지 않는다.
합성 예제 결과도 전문 도구 통합, 모든 분야의 실전 풀이, Codex 판단 성능을 검증하지 않는다.
