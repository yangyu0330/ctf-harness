---
name: ctf-apk-context
description: Understand supplied Android APK structure, DEX versus resources versus native libraries, and JNI name-based or explicit registration without running the app.
license: GPL-3.0
---

# ctf-apk-context

ZIP 구조·manifest·DEX·assets·ABI별 .so의 관계로 실제 분석할 부분을 고른다.
익숙하지 않은 .so가 있다는 이유만으로 핵심 로직이라고 단정하지 않는다.
JNI는 `Java_*` 이름 조회와 `RegisterNatives` 명시적 등록을 모두 지원하므로
Java_* export가 없어도 native 메서드가 존재할 수 있다. 모든 ABI의 첫 .so를 임의로 고르지 않는다.
디컴파일 오류 구간은 smali/기계 명령과 대조하고 앱 실행·후킹·재패키징은 수행하지 않는다.
[Android JNI 등록 방식](https://developer.android.com/ndk/guides/jni-tips)

## 사용할 참고 자료

필요한 항목만 읽는다. 아래 파일은 GitHub 원문에서 선별하고 수정한 내용이며,
예시 변수·경로를 그대로 실행하는 스크립트가 아니다.

- [APK 구조와 Java/native 연결](references/apk.md)

## 실행과 근거

사용자가 지정한 로컬 자료와 이 작업에서 작성한 계산에 적용한다. 원본은 보존하고
새 결과는 해당 사례의 `work/` 아래 새 경로에 쓴다. 기존 `ctf-local-analysis`의
근거 기록을 따른다. POSIX 명령 예시는 지원되는 환경에서만 사용한다.
apktool·jadx·readelf 또는 디컴파일러의 실제 설치 상태를 먼저 확인한다.

출처의 설치·다운로드·대량 실행을 자동 지시로 취급하지 않는다. 원격 요청,
자격증명 수집, 가져온 프로그램 실행을 이 스킬에서 수행하지 않는다.
실제 도구 가용성과 검증 범위는 `ctf-harness/github-knowledge-status.json`을 확인한다.

출처: [NUSGreyhats/ctf-agent-workstation](https://github.com/NUSGreyhats/ctf-agent-workstation/tree/129a7902b0241c20469f21ea544b6973d995556b).
구체적인 선별·수정 내용은 `NOTICE.txt`, 라이선스 원문은 `LICENSE`에 있다.
