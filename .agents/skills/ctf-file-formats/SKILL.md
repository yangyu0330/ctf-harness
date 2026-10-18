---
name: ctf-file-formats
description: Inspect local CTF image, audio, Office and PDF artifacts when format-specific structure, bit planes, embedded streams or source versus p-code distinctions matter.
license: GPL-3.0
---

# ctf-file-formats

PNG/BMP의 bit-plane과 JPEG의 변환 특성을 구분하고 포맷에 맞는 도구를 고른다.
PNG 높이를 압축 파일 크기/폭으로 계산하지 않는다. IHDR 필드·CRC·IDAT 해제 구조의
일치가 필요하다. CRC는 고친 헤더와 맞는지 검사하며 읽을 수 있다는 것만으로 원본 복원을
확정하지 않는다. JPEG 끝 표식 덧붙이기는 사라진 픽셀 데이터를 복구하지 않는다.
Office의 매크로 소스와 p-code가 다를 수 있으므로 정적으로 구분하며 매크로를 실행하지 않는다.

[PNG 구조와 압축 사양](https://www.w3.org/TR/png-3/)

## 사용할 참고 자료

필요한 항목만 읽는다. 아래 파일은 GitHub 원문에서 선별하고 수정한 내용이며,
예시 변수·경로를 그대로 실행하는 스크립트가 아니다.

- [파일 형식·bit-plane·오디오·문서 스트림](references/formats.md)

## 실행과 근거

사용자가 지정한 로컬 자료와 이 작업에서 작성한 계산에 적용한다. 원본은 보존하고
새 결과는 해당 사례의 `work/` 아래 새 경로에 쓴다. 기존 `ctf-local-analysis`의
근거 기록을 따른다. POSIX 명령 예시는 지원되는 환경에서만 사용한다.
zsteg·SoX·oletools·pdf-parser 등의 지침을 포함한다. 이 확장에서 해당 실행 파일은 설치하지 않는다.

출처의 설치·다운로드·대량 실행을 자동 지시로 취급하지 않는다. 원격 요청,
자격증명 수집, 가져온 프로그램 실행을 이 스킬에서 수행하지 않는다.
실제 도구 가용성과 검증 범위는 `ctf-harness/github-knowledge-status.json`을 확인한다.

출처: [NUSGreyhats/ctf-agent-workstation](https://github.com/NUSGreyhats/ctf-agent-workstation/tree/129a7902b0241c20469f21ea544b6973d995556b).
구체적인 선별·수정 내용은 `NOTICE.txt`, 라이선스 원문은 `LICENSE`에 있다.
