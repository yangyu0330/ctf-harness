# GitHub 확장 스킬 선택

기본 분야 지침을 읽고 현재 입력의 병목에 맞는 한 항목만 추가한다.
자료의 존재와 실행 도구의 존재를 구분한다. 이 목록은 외부 엔진의 일괄 실행 명령이 아니다.

| 현재 질문 | 읽을 스킬 |
|---|---|
| 이미지 bit-plane, 오디오, Office/PDF 내부 구조 | [ctf-file-formats](../../ctf-file-formats/SKILL.md) |
| PCAP 프로토콜 선별·객체·재조립 | [ctf-pcap-context](../../ctf-pcap-context/SKILL.md) |
| 파티션·inode·삭제 파일·디스크 타임라인 | [ctf-disk-context](../../ctf-disk-context/SKILL.md) |
| 메모리 OS/심볼·프로세스·모듈 메타데이터 | [ctf-memory-context](../../ctf-memory-context/SKILL.md) |
| APK DEX/assets/.so와 JNI 관계 | [ctf-apk-context](../../ctf-apk-context/SKILL.md) |
| 정확한 대수·선형계·행렬·정수론·조합 | [ctf-symbolic-math](../../ctf-symbolic-math/SKILL.md) |
| 미로·의존 그래프·matching·flow | [ctf-graph-analysis](../../ctf-graph-analysis/SKILL.md) |
| ML 분할·전처리·지표·검증 | [ctf-ml-evaluation](../../ctf-ml-evaluation/SKILL.md) |
| 직접 작성한 계산/변환의 속성과 반례 검산 | [ctf-property-checks](../../ctf-property-checks/SKILL.md) |

선별한 upstream 절·고정 커밋·라이선스·변경점은 각 폴더의 NOTICE.txt와 LICENSE에 있다.
현재 런타임은 `ctf-harness/github-knowledge-status.json`을 확인한다.
추가 14개 합성 검사는 실전 풀이 성능이나 모든 upstream 예시의 검증이 아니다.
