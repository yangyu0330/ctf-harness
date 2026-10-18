# 공격 에이전트·취약점 분석 도구 조사

2026-10-19에 README, 고정 커밋의 LICENSE와 선택 구현 파일 일부를 읽었다.
전체 감사·성능 재현·설치는 하지 않았다. 프로젝트의 성능 주장은 우리 결과가 아니다.
URL·커밋·파일 해시·읽은 범위는 [security-research.lock.json](../ctf-harness/security-research.lock.json)에 있다.

| 후보 | 활용할 부분 | 판단 |
|---|---|---|
| [Strix](https://github.com/usestrix/strix) | 실행 backend와 세션 수명 관리, 발견 뒤 검증 | 환경 어댑터 후보. Docker 권한·네트워크·mount 검토 필요. Apache-2.0 |
| [Shannon](https://github.com/KeygraphHQ/shannon) | 유형별 검증 큐와 필수 산출물 | 웹 검증 흐름 참고. 전체 엔진 도입 보류. AGPL-3.0 |
| [CAI](https://github.com/aliasrobotics/cai) | 전문 역할의 선택과 위임 | 현재 archived. MIT 기반 부분과 연구용 제한 부분이 섞여 있어 참고만 유지 |
| [CyberGym](https://github.com/sunblaze-ucb/cybergym) | 풀이 에이전트와 별도 재현 검증 | 평가 구조 참고. 대용량 자료·컨테이너 다운로드 없음. Apache-2.0 |
| [OSS-Fuzz-Gen](https://github.com/google/oss-fuzz-gen) | 컴파일·실행·커버리지·의미 오류의 구분 | 실패 종류에 따른 개선 설계 참고. 퍼징 연결은 후속. Apache-2.0 |
| [angr](https://github.com/angr/angr) | 성공/실패 경로 조건을 이용한 심볼릭 탐색 | 리버싱 어댑터 후보. 구체 입력 재검산 필요. BSD-2-Clause |
| [Semgrep](https://github.com/semgrep/semgrep) | 위치가 연결된 구조화 소스 분석 결과 | 읽을 구간을 줄이는 첫 도구 후보. 취약성 증명과 구분. 확인한 코드 LGPL-2.1 |

국가·스타 수로 성능을 추정하지 않았다. 특히 CAI를 단순 MIT 또는 현재 유지보수 중인 후보로 분류하지 않는다.
이전에 검토한 Vulnhuntr 문맥 선택은 [앞선 조사](UPGRADE-2026-10-19.md)에 유지한다.

| 관측된 부족함 | 실험할 변경 | 평가 지표 |
|---|---|---|
| 관련 함수를 찾느라 많은 소스를 읽음 | Semgrep 위치 → 관련 소스 발췌 | 정답률, 읽은 문자·토큰, 실행 시간 |
| 웹 결과의 실제 효과를 확인하지 못함 | Shannon/Strix의 검증 산출물·실행 수명 관리 참고 | 재현율, 거짓 성공 주장, 초기화 성공 |
| 리버싱 경로 제약을 반복해서 수작업 분석 | 작은 angr find/avoid 어댑터 | 도달 조건, 경로 수, 시간, 원본 검산 |
| 퍼징 실패의 원인을 구분하지 못함 | OSS-Fuzz-Gen 단계별 결과 구조 참고 | 빌드 실패/무효 입력/유효 크래시 구분 |
| 모델의 정답 선언을 믿게 됨 | CyberGym의 외부 검증 분리 | 별도 검산과 플랫폼 판정의 일치 |

도구 실행 시간과 출력 토큰도 총비용에 포함한다. 주요 변경 한 가지씩 평가하며 개선안에는 dev 자료만 사용한다.
이번에는 외부 코드를 실행 경로에 복사하지 않았다. 캠페인의 입력 고정, JSONL 계측, 원인 가설과 관찰 구분,
별도 판정 연결, 비교 채택 기준은 직접 작성했다. 후보 설치·실행 실험은 후속 작업이다.
