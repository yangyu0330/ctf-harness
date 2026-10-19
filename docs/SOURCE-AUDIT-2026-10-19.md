# CTF 후기 출처·작성자·주장 검증 기록

검토일: 2026-10-19. 대상: [기존 후기 조사](PRACTITIONER-RESEARCH-2026-10-19.md)의 **17개 출처와 10개 작성자·팀**.
작성자의 공개 활동을 확인하는 일과, 글의 성능 주장을 검증하는 일을 분리했다.
이 기록의 판정은 공개 근거의 범위에 관한 것이며 사람의 정직성이나 실력을 점수화한 것이 아니다.

## 확인 결과

- **기관 자료에서 관련 활동을 확인:** cryptax는 Ph0wn 공식 운영진 페이지, 마준영은 SK쉴더스 자료,
  山田哲史는 Dirbato 공식 인터뷰, naruse는 Cloudbase 공식 발표와 연결된다.
  소속기관의 발표는 인물·활동을 확인하는 근거이며 해당 하네스의 우월성에 대한 독립 실험은 아니다.
- **공개 구현과 작성자 연결을 확인:** Veria의 stuxf, BoxPwnr의 0ca, Cairn의 l3yx는 GitHub 기여자·프로젝트 연결을 확인했다.
  현재 커밋을 고정했지만 이것이 대회 당시 실행한 버전이라는 증거는 없다.
- **추가 확인이 필요한 개인 후기:** yt_5246은 블로그 작성자, dooly는 자기소개,
  박상우는 공개 게시물과 프로필 검색 결과까지 확인했다. 기관 경력이나 정량 성능을 확정할 자료는 부족하다.
  이 경우에도 구체적인 실패 경험은 실험 가설의 출처로 보존한다.
- **성능의 독립 재현:** 이번 검토에서 수행하지 않았다. Veria의 팀 1위 표시는 CTFtime 기록과 대조했지만,
  52개 문제의 무개입 해결·전체 비용까지 검증한 것은 아니다.

## 작성자 확인표

프로필의 팔로워·좋아요·저장소 별 수는 신뢰도 기준으로 사용하지 않았다.
기관의 자기 발표, 개발자의 저장소, 독립 결과 기록이 무엇을 뒷받침하는지 각각 구분한다.

| ID / 작성자 | 확인한 공개 근거 | 활용 범위와 남은 한계 |
|---|---|---|
| A1 / **yt_5246** | 블로그 작성자와 HTML author 메타데이터만 확인. [근거 1](https://yt5246.tistory.com/142) | 개발 아이디어의 직접 후기. 전문가 경력·대회 성능을 보증하는 근거로 사용하지 않음. |
| A2 / **dooly** | 본인 Whoami에 국내 보안업체 컨설턴트·레드팀 연구 활동을 기재. 고용기관 독립 확인 없음. [근거 1](https://binwalk.me/about/) | 실행 기반의 설계 경험으로 참고. 직함·효율 주장은 자기보고. |
| A3 / **마준영 / EQST** | SK쉴더스 공식 2026-06-15 자료가 EQST 마준영 선임의 활동을 명시. [근거 1](https://www.skshieldus.com/security-insights/news/skshieldus-ai-redteam-judgementday) | 소속기관 자료로 활동을 확인할 수 있음. 해당 자료는 Judgement Day이므로 HAL CTF 5위·29문제를 교차 검증하지 않음. |
| A4 / **박상우** | 공개 프로필 검색 결과에 레피소드 연결이 보임; 프로필 직접 열기는 999로 실패. [근거 1](https://kr.linkedin.com/in/sang-woo-park-158685393/ko) | 추가 검증이 필요한 실험 가설. 20%·시간 단축 수치는 도입 근거로 단독 사용하지 않음. |
| A5 / **Stephen Xu / Veria Labs** | 개인 About와 LinkedIn의 이름·회사 연결, 저장소 기여자 stuxf 확인. [근거 1](https://stuxf.dev/about/) · [근거 2](https://github.com/verialabs/ctf-agent) · [근거 3](https://ctftime.org/team/386539/) | 제작자·공개 구현의 추적성이 좋음. 순위 대조는 무개입·52/52·비용 효율의 검증과 별개. |
| A6 / **0ca (GitHub 표시명 Francisco Oca)** | GitHub 공개 프로필 표시명과 프로젝트 기여 확인. 실명 인증·현재 고용기관 검증은 하지 않음. [근거 1](https://github.com/0ca) · [근거 2](https://github.com/0ca/BoxPwnr) · [근거 3](https://github.com/0ca/BoxPwnr-Traces) | 재현 자료로 이어지는 경로가 있음. 해당 회고는 사람 개입·날짜 불일치·일부 trace 누락을 반영해 읽어야 함. |
| A7 / **cryptax / Axelle Apvrille** | Ph0wn 공식 조직 페이지가 이름·cryptax·Lead Organizer·Fortinet을 함께 명시. [근거 1](https://ph0wn.org/contact/) | 분야 경험을 뒷받침하는 기관 자료가 있음. 해당 실험의 정답률·효율 일반화는 별도 근거 필요. |
| A8 / **l3yx / 淚笑** | 블로그 닉네임과 GitHub l3yx, 연결된 Cairn 기여자 기록 일치. [근거 1](https://l3yx.github.io/about/) · [근거 2](https://github.com/l3yx) · [근거 3](https://github.com/oritera/Cairn) | 구현을 추적할 수 있는 개발자 후기. 순위·최강·보편적 우월성 주장은 별도 검증 필요. |
| A9 / **山田哲史 / Dirbato** | Dirbato 공식 2023 인터뷰에 인물·당시 소속·CTF 참가 이력; 현재 Qiita 프로필에도 조직 연결. [근거 1](https://note.com/dirbato/n/n8c5f195983f8) · [근거 2](https://qiita.com/dirbato-tetsushiyamada) | 인물·관련 경험 연결이 확인되고 한계 설명이 구체적. 공식 경력이 v3의 효과를 입증하지는 않음. |
| A10 / **naruse / 成瀬 真 / Cloudbase** | 회사 2026-08 보도자료에서 VP of Engineering 成瀬 真와 참가 소감 명시. [근거 1](https://cloudbase.co.jp/news/20260820) | 실제 참가·역할에 대한 소속기관 근거 있음. 팀 2위와 개인 설계 효과를 분리. |

## 보존한 자료와 다시 확인하는 방법

- [출처·작성자·설계 판단 원장](research/ctf-practitioners-2026-10-19/sources.json): 17개 출처의 원문 URL,
  작성자, 게시일의 근거, 원문에서 찾을 위치, 짧은 정확 인용, 주장의 범위·한계, 설계 판단과의 연결.
- [HTTP 확인 기록](research/ctf-practitioners-2026-10-19/http-receipts.json): 원문·확인 자료 30개 URL의
  요청 시각, 최종 URL, 상태 코드, 수신한 응답의 SHA-256. 200 응답만으로 본문·작성자를 검증했다고 보지 않는다.
- [GitHub 고정 기록](research/ctf-practitioners-2026-10-19/github-receipts.json): 저장소 4개의 현재 HEAD,
  README blob 식별자·커밋 고정 링크, 공개 기여자 연결. README 확인과 코드 실행 검증은 구분한다.
- [Reverser 원문 확인](research/ctf-practitioners-2026-10-19/k1-extract.json): 직접 HTTP로 확인한
  작성자·게시/수정 메타데이터와 한계 문단의 정확 인용.

원문 전체를 복제한 아카이브는 아니다. 인용·위치·URL을 통해 근거를 다시 찾을 수 있게 남겼다.
응답 해시는 수신한 바이트의 지문이며, 작성자의 신원·내용의 진실성·공인 시각을 인증하지 않는다.
페이지가 사라지면 보존한 발췌 밖의 내용은 이 자료만으로 복원할 수 없다.

검토할 때는 **설계 제안 → 출처 ID → 정확 인용과 문단 위치 → 원문 → 작성자 확인 자료** 순으로 따라가면 된다.
공개 성적을 판단하려면 대회 당시 버전·전체 분모·원본 로그·사람 개입·판정 출처가 추가로 필요하다.

## 원문별 근거 카드

다음 인용은 원문에서 그대로 찾을 수 있는 짧은 구간이다. 한국어 설명은 조사자의 요약이다.
### K1 — Reverser 제작 Part 1

[원문](https://yt5246.tistory.com/142) · 작성자: yt_5246 · 게시일: 2026-08-24T13:10:16+09:00.
날짜 근거: HTML article:published_time; modified 2026-08-25T14:17:46+09:00.

> Reviewer는 Solver가 끝난 뒤에만 실행된다.

위치: **14. 만들고 나서 보인 한계**. 사후 Reviewer만으로 풀이 도중 반복을 감지하지 못했다고 서술.
확인 범위: 2026-10-19 본문 직접 HTTP 추출; 기본 웹 열기는 timeout. **한계:** 현재 후속 버전의 성능, 공식 경력·대회 성적, 공개 코드 연결은 확인하지 않음.

### K2 — AI CTF Solver Platform 개발기

[원문](https://binwalk.me/post/building-ai-ctf-solver-platform/) · 작성자: dooly · 게시일: 2026-02-14.
날짜 근거: 본문 표시일.

> browser refreshes must not lose session state

위치: **Challenge #4: Session State Management / CTF Solving Pipeline**. 문제별 Codex 세션과 재연결·상태 보존을 설명.
확인 범위: 기존 조사에서 본문과 관련 구간 확인. **한계:** 설계 설명과 일부 코드 조각; 저장소 전체·성능 비교·고용기관은 확인하지 않음.

### K3 — EQST의 HAL CTF 참가 후기

[원문](https://kr.linkedin.com/posts/majunyoung_defcon34-aivillage-halctf-activity-7497557004530651136-B0ma) · 작성자: 마준영 · 게시일: 미확인/상대 날짜.
날짜 근거: LinkedIn 상대 날짜; 정확한 게시일 미확인.

> 실패 로그를 분석해 수정한 뒤 다시 투입하는 과정을 반복했습니다.

위치: **게시물 첫 두 문단**. HAL CTF 5위·29문제 및 운영자가 로그를 보고 수정·재배포했다고 보고.
확인 범위: 공개 게시물 본문 재확인. **한계:** 회사 자료는 작성자의 EQST 활동을 뒷받침하지만 다른 대회 자료다. HAL CTF 순위·무개입 여부의 독립 검증 아님.

### K4 — 공격 경로 추천 기능 개발 후기

[원문](https://kr.linkedin.com/posts/sang-woo-park-158685393_pentesting-agent-ctf-activity-7492243484343705600-QuGY) · 작성자: 박상우 · 게시일: 미확인/상대 날짜.
날짜 근거: LinkedIn 상대 날짜; 정확한 게시일 미확인.

> 완전 탐색 횟수가 정성적 평가로 약 20% 감소한 것으로 판단됩니다.

위치: **결과는, 완전 탐색 횟수가… 문단**. 약 20% 감소를 정성적 판단으로 보고하고 한 문제의 시간 단축을 제시.
확인 범위: 기존 본문 확인; 이번 검색에서도 게시물 내용 확인. **한계:** 문제 집합·모델·반복·로그·코드 연결 미확인. 수치의 일반화 및 인과 주장 보류.

### E1 — Veria의 BSidesSF 에이전트 참가 후기

[원문](https://www.linkedin.com/posts/stuxf_we-built-an-autonomous-ctf-solving-agent-activity-7441926190367449088-qvn3) · 작성자: Stephen Xu · 게시일: 미확인/상대 날짜.
날짜 근거: LinkedIn 상대 날짜; 정확한 게시일 미확인.

> The agent races multiple AI models

위치: **게시물 첫 문단**. 여러 모델의 병렬 풀이 및 BSidesSF 2026 52/52·1위 보고.
확인 범위: 공개 게시물 본문 재확인. **한계:** CTFtime은 팀 순위만 대조한다. 52개 전부의 무개입 처리·비용 효율·대회 코드 버전은 검증하지 않음.

### E1r — Veria CTF agent 저장소 설명

[원문](https://github.com/verialabs/ctf-agent) · 작성자: Veria Labs · 게시일: 미확인/상대 날짜.
날짜 근거: 커밋 날짜는 github-receipts.json 참조.

> races multiple AI models

위치: **README: CTF Agent / Results / architecture**. 공개 저장소와 stuxf의 기여를 확인; 병렬 모델 구성 설명 존재.
확인 범위: GitHub README·메타데이터·기여자 API 확인. **한계:** E1과 같은 제작자의 자료이므로 독립된 성능 검증으로 세지 않음. 코드를 실행·전수 감사하지 않음.

### E2 — BoxPwnr NeuroGrid 참가 회고

[원문](https://0ca.github.io/ctf/ai/security/2025/11/28/neurogrid-ctf-writeup.html) · 작성자: 0ca (GitHub 표기: Francisco Oca) · 게시일: 2025-11-28.
날짜 근거: 게시일/경로; 본문 대회 연도와 불일치.

> Human-in-the-Loop with Cursor

위치: **Phase 3: Human-in-the-Loop with Cursor / Phase 4: Claude Code**. 모델·하네스 전환과 사람 개입이 함께 서술됨.
확인 범위: 기존 본문 확인; 공개 프로젝트·trace 저장소 존재 재확인. **한계:** 동일 조건 비교가 아니며 일부 trace 누락을 명시. trace 저장소 존재는 전체 경기 로그 검증을 뜻하지 않음.

### E3 — Insomni'hack의 스킬·도구 설정 경험

[원문](https://cryptax.medium.com/agent-skills-setup-for-insomnihack-ctf-c7c2b3c2e0f3) · 작성자: cryptax / Axelle Apvrille · 게시일: 2026-04-13.
날짜 근거: 본문 게시일; 2026-04-17 수정 언급.

> I can’t remember exactly

위치: **challenge 실행 시작 문단 / lessons learned**. 작은 도구 구성 경험, 모델 기억의 불확실성, 사람의 답 선택과 토큰 한도를 설명.
확인 범위: 기존 기본 웹 도구로 본문 확인; 직접 HTTP는 이번에 403. **한계:** 전문 경력과 이 소규모 실험의 일반화 가능성을 구분. 성능 비교로 사용하지 않음.

### C1a — Cairn TCH 온라인전 회고

[원문](https://l3yx.github.io/2026/04/21/%E5%9B%BD%E5%86%85%E6%9C%80%E5%BC%BA-AI-%E6%B8%97%E9%80%8F%E6%B5%8B%E8%AF%95-Agent-%E2%80%94%E2%80%94-TCH%C2%B7%E8%85%BE%E8%AE%AF%E4%BA%91%E9%BB%91%E5%AE%A2%E6%9D%BE%E7%AC%AC%E4%BA%8C%E5%B1%8A%E6%99%BA%E8%83%BD%E6%B8%97%E9%80%8F%E6%8C%91%E6%88%98%E8%B5%9B-%E5%94%AF%E4%B8%80-AK-%E6%88%98%E9%98%9F%E5%A4%8D%E7%9B%98/) · 작성자: l3yx / 淚笑 · 게시일: 2026-04-21.
날짜 근거: 본문 게시일.

> 也依旧只能排到第四名

위치: **比赛介绍 / 赛前准备和战队情况 / 比赛成本和表现数据**. 전체 문제 해결·온라인전 4위·설정과 병렬 처리 문제·사람 힌트를 보고.
확인 범위: 기존 본문 확인. **한계:** 공식 순위 페이지 본문 확인 불가. 온라인전 순위와 후속 종합 순위 구분; 완전 무개입이라고 판단하지 않음.

### C1b — Cairn 하네스 설계 회고

[원문](https://l3yx.github.io/2026/05/27/%E4%B8%A4%E5%B1%8ATCH%E4%B9%8B%E5%90%8E-%E2%80%94%E2%80%94-AI-%E6%B8%97%E9%80%8F%E6%B5%8B%E8%AF%95-Agent-%E7%9A%84-Harness-%E5%B7%A5%E7%A8%8B%E6%BC%94%E8%BF%9B%E3%80%81%E9%98%B2%E5%BE%A1%E4%B8%8E%E6%88%91%E7%9A%84%E6%80%9D%E8%80%83/) · 작성자: l3yx / 淚笑 · 게시일: 2026-05-27.
날짜 근거: 본문 게시일.

> Fact/Intent/Hint

위치: **AI 自动化渗透已经到来 / 状态、行动、控制**. 본인 Cairn의 Fact/Intent/Hint 공유 상태와 고정 역할을 줄인 구조 설명.
확인 범위: 기존 본문 확인; 연결된 Cairn README·l3yx 기여 확인. **한계:** 다른 참가팀에 대한 요약은 이 글 저자의 관찰이다. 우리 조사에서 해당 팀들 원자료를 모두 읽은 것은 아님.

### J1a — Dirbato 초기 멀티에이전트 CTF 회고

[원문](https://qiita.com/dirbato-tetsushiyamada/items/d1431d4e85e5faa97953) · 작성자: 山田哲史 · 게시일: 2026-02-10.
날짜 근거: 본문 게시일.

> 一切使っていませんでした

위치: **振り返り / うまくいったところ / 課題**. 메모리 점검 기능 미사용과 결과 회수의 병렬 처리 문제를 기록.
확인 범위: 기존 본문 관련 구간 확인. **한계:** 기능이 정의됐다는 사실과 실제 호출을 구분. 순위·전체 로그를 독립 재검증하지 않음.

### J1b — CTF Solver v3 회고

[원문](https://qiita.com/dirbato-tetsushiyamada/items/ca0166e10cb7f560fbe0) · 작성자: 山田哲史 · 게시일: 2026-06-21.
날짜 근거: 본문 게시일.

> 本命機能が一度も動かなかった

위치: **この記事でわかること / 결과와 기능 미사용 회고**. 전체 해결 보고와 핵심 분석 경로 미사용을 명확히 구분.
확인 범위: 기존 본문 확인. **한계:** 전체 해결이 새 기능의 효과를 증명하지 않는다고 저자도 명시; 다른 대회와의 직접 비교 불가.

### J2 — Cloud Village CTF naruse 참가 회고

[원문](https://techblog.cloudbase.co.jp/entry/2026/08/18/090647) · 작성자: naruse / 成瀬 真 · 게시일: 2026-08-18.
날짜 근거: 본문 게시일.

> 私（naruse）個人のやり方です

위치: **はじめに / 네 층 구성 / NOTES와 WRITEUP 설명**. 개인 설계와 팀 운영을 구분하며 팀 성과와 개인 26문제 제출을 별도로 설명.
확인 범위: 기존 본문 확인; 회사 보도자료에서 인물·역할·참가를 확인. **한계:** 회사 글도 같은 이해관계의 자료다. 하네스별 효과·개인 제출 수를 독립 재평가하지 않음.

### S1 — EnIGMA 저자 프로젝트 페이지

[원문](https://enigma-agent.com/) · 작성자: Talor Abramovich 외 · 게시일: 미확인/상대 날짜.
날짜 근거: 연구 사이트; 뉴스 날짜는 게시일로 사용하지 않음.

> hallucinated observations without interacting with the environment

위치: **Introduction / Results / News**. 상호작용 도구 및 관찰 없이 결과를 생성하는 실패를 연구 대상으로 설명.
확인 범위: 저자 요약 사이트와 공개 논문·코드 링크 확인. **한계:** 논문 전체·실험 재현·모든 저자의 경력은 검토하지 않음. 현재 Codex의 성능 수치로 전용 불가.

### S2 — Autonomous LLM Agents & CTFs: A Second Look

[원문](https://arxiv.org/abs/2605.21497) · [확인 버전](https://arxiv.org/abs/2605.21497v1) · 작성자: Youness Bouchari 외 · 게시일: 미확인/상대 날짜.
날짜 근거: 버전 v1; arXiv 페이지의 날짜·채택 표기는 별도 독립 검증하지 않음.

> 19/30 solved tasks

위치: **Abstract**. Web 30문제의 기본 에이전트 기준선과 구조화의 비용·일관성 이점을 초록에서 보고.
확인 범위: arXiv 초록·메타데이터 확인. **한계:** 본문 실험설계·코드·통계·학회 채택을 독립 확인하지 않음. 모든 CTF 분야로 일반화 불가.

### S3 — CTFusion 연구 초록

[원문](https://arxiv.org/abs/2605.11504) · [확인 버전](https://arxiv.org/abs/2605.11504v2) · 작성자: Dongjun Lee, Ga-eun Bae, Insu Yun · 게시일: 2026-05-12.
날짜 근거: v1 제출; 확인한 최신 표기는 v2 2026-07-11.

> current CTF benchmarks reuse existing challenges

위치: **Abstract**. 기존 CTF 재사용과 검색으로 생기는 오염, 실시간 평가 방식을 설명.
확인 범위: arXiv 초록·버전 메타데이터 확인. **한계:** 전체 실험·원자료·공개 구현을 재현하지 않음.

### S4 — HAL CTF 공식 대회 안내

[원문](https://aivillage.org/blog/halctf/) · 작성자: AI Village · 게시일: 2026-07-24.
날짜 근거: 본문 게시일.

> you get more points if you use smaller models

위치: **소개 / Models / Scoring 관련 문단**. 제공 모델·작은 모델의 점수 보정·컨테이너 기반 실행 조건 안내.
확인 범위: 주최자 공식 안내 본문 확인. **한계:** 대회 규칙 자료이며 EQST 등 특정 팀의 순위·해결 수를 증명하는 자료가 아님.

## 설계 판단과 출처의 연결

| 판단 ID | 우리의 권고 | 근거 | 추론의 한계 |
|---|---|---|---|
| H01 | 풀이 도중 진전 점검을 별도로 둔다 | [K1](https://yt5246.tistory.com/142), [J1a](https://qiita.com/dirbato-tetsushiyamada/items/d1431d4e85e5faa97953) | 실패 경험에 기반한 설계 가설; 우리 환경의 추가 효과 미측정. |
| H02 | 기본 Codex와 같은 환경에서 비교한다 | [E2](https://0ca.github.io/ctf/ai/security/2025/11/28/neurogrid-ctf-writeup.html), [C1b](https://l3yx.github.io/2026/05/27/%E4%B8%A4%E5%B1%8ATCH%E4%B9%8B%E5%90%8E-%E2%80%94%E2%80%94-AI-%E6%B8%97%E9%80%8F%E6%B5%8B%E8%AF%95-Agent-%E7%9A%84-Harness-%E5%B7%A5%E7%A8%8B%E6%BC%94%E8%BF%9B%E3%80%81%E9%98%B2%E5%BE%A1%E4%B8%8E%E6%88%91%E7%9A%84%E6%80%9D%E8%80%83/), [S2](https://arxiv.org/abs/2605.21497) | 기본 에이전트와 추가 구조를 비교할 이유; Codex 우월성을 입증한 자료는 아님. |
| H03 | 분야 지침을 필요할 때 선택한다 | [J1b](https://qiita.com/dirbato-tetsushiyamada/items/ca0166e10cb7f560fbe0), [J2](https://techblog.cloudbase.co.jp/entry/2026/08/18/090647) | 서로 다른 설계의 직접 경험; 선택 로딩의 효과는 우리 비교에서 확인. |
| H04 | 가치가 높은 문제에 제한된 병렬 경쟁을 시험한다 | [E1](https://www.linkedin.com/posts/stuxf_we-built-an-autonomous-ctf-solving-agent-activity-7441926190367449088-qvn3), [E1r](https://github.com/verialabs/ctf-agent) | 공개 구조의 차용 후보; 동일 예산 이득은 미검증. |
| H05 | 기능의 호출·사용·기여를 계측한다 | [J1a](https://qiita.com/dirbato-tetsushiyamada/items/d1431d4e85e5faa97953), [J1b](https://qiita.com/dirbato-tetsushiyamada/items/ca0166e10cb7f560fbe0) | 기능 미사용이라는 직접 부정 증거에 근거한 평가 설계. |
| H06 | 사람 개입을 별도 집계한다 | [K3](https://kr.linkedin.com/posts/majunyoung_defcon34-aivillage-halctf-activity-7497557004530651136-B0ma), [E2](https://0ca.github.io/ctf/ai/security/2025/11/28/neurogrid-ctf-writeup.html), [E3](https://cryptax.medium.com/agent-skills-setup-for-insomnihack-ctf-c7c2b3c2e0f3) | 무개입 주장과 실제 운영 지원을 구분하기 위한 기록 조건. |
| H07 | 답 노출·검색 오염과 미노출 평가를 구분한다 | [S3](https://arxiv.org/abs/2605.11504) | 연구 초록의 문제 제기; 자체 노출 이력 관리에 적용. |
| H08 | 안정된 도구·세션·실행 경로를 먼저 갖춘다 | [K2](https://binwalk.me/post/building-ai-ctf-solver-platform/), [S1](https://enigma-agent.com/) | 실행 기반의 필요성에 대한 관찰; 특정 제품이 최고라는 근거는 아님. |
| H09 | 대회 점수·규칙에 맞춰 자원을 배분한다 | [C1a](https://l3yx.github.io/2026/04/21/%E5%9B%BD%E5%86%85%E6%9C%80%E5%BC%BA-AI-%E6%B8%97%E9%80%8F%E6%B5%8B%E8%AF%95-Agent-%E2%80%94%E2%80%94-TCH%C2%B7%E8%85%BE%E8%AE%AF%E4%BA%91%E9%BB%91%E5%AE%A2%E6%9D%BE%E7%AC%AC%E4%BA%8C%E5%B1%8A%E6%99%BA%E8%83%BD%E6%B8%97%E9%80%8F%E6%8C%91%E6%88%98%E8%B5%9B-%E5%94%AF%E4%B8%80-AK-%E6%88%98%E9%98%9F%E5%A4%8D%E7%9B%98/), [S4](https://aivillage.org/blog/halctf/) | 개별 대회 조건의 차이; 다른 대회 순위를 직접 비교하지 않음. |
| H10 | 재사용 지식의 오류와 출처도 검토한다 | [J2](https://techblog.cloudbase.co.jp/entry/2026/08/18/090647) | 지식 유지·수정의 실전 경험; 전체 writeup을 평가에 주입할 근거는 아님. |

위 권고는 우리 환경에서의 비교 실험 전이다. 출처를 읽었다는 이유로 기능의 채택이나 성능 향상을 확정하지 않는다.

## 재확인으로 보완한 사항

1. **Reverser 게시일:** 처음 조사에서는 확인하지 못했으나 직접 HTML의 메타데이터로
   2026-08-24 게시, 2026-08-25 수정 표시를 확인했다. 이는 사이트가 제공한 값이며 공인 타임스탬프는 아니다.
2. **Veria 순위:** [CTFtime 팀 기록](https://ctftime.org/team/386539/)에 BSidesSF 2026 1위가 표시된다.
   [주최 측 점수판](https://ctf.bsidessf.net/scoreboard)은 읽지 못했다. CTFtime은 제3자 기록 대조이며 AI의 전 과정 검증이 아니다.
3. **같은 출처의 중복:** LinkedIn과 본인 GitHub, 직원 블로그와 회사 보도자료는 서로 연결되지만,
   독립된 성능 검증 두 건으로 계산하지 않는다.
4. **서로 다른 대회:** SK쉴더스 확인 자료의 Judgement Day와 LinkedIn의 HAL CTF는 다른 대회다.
   Cairn 온라인전 4위와 후속 종합 순위도 구별한다.
5. **연구 자료의 범위:** S2·S3는 초록을 읽었고 S1은 저자 요약 페이지를 읽었다.
   초록에 나온 채택·성능 문구를 우리가 별도로 재현하거나 학회 자료로 검증한 것은 아니다.

## 접근 실패·불일치도 보존

- Reverser 기본 웹 열기는 시간 초과였으나 Part 1은 직접 HTTP 추출로 확인했다.
  Part 2·3은 기존 조사에서 본문을 읽지 못했고, Part 3 검색 발췌만으로 후속 구현을 검증했다고 표시하지 않았다.
- cryptax 글은 기본 웹 도구로 본문을 읽었지만 이번 직접 HTTP 요청은 403이었다.
  SK쉴더스 자료도 기본 웹 도구로 읽었으나 직접 HTTP는 403이었다. 경로별 결과를 구별한다.
- 박상우 프로필은 검색 결과만 확인되었고 직접 열기는 999였다. 공개 게시물의 열람 성공과 구별한다.
- [Tencent 대회 페이지](https://zc.tencent.com/hackathon)는 본문을 얻지 못했고,
  저자가 연결한 [결과 안내](https://mp.weixin.qq.com/s/0qqRpdfNsgAUXuqqVjZ8gA)도 열리지 않아 순위 확인 근거로 쓰지 않았다.
- [BSidesSF 안내](https://bsidessf.org/ctf)의 CTFtime 링크는 열어 보니 2025 행사로 연결됐다.
  이를 2026 결과의 근거로 쓰지 않았다.
- BoxPwnr 회고의 게시일과 본문 대회 연도 표기가 맞지 않는 점, 사람 개입 및 일부 trace 누락을 계속 표시한다.

자료 수집에는 기본 웹 도구, 직접 HTTP, GitHub API를 사용했다. Firecrawl은 호출하지 않았다.
