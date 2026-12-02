# haedaplaw.com

BK법률사무소 최염 변호사(이혼·형사) 홈페이지. GitHub Actions가 자동으로 만들고 배포합니다.

## 어떻게 돌아가나
- `main`에 올리면 → Actions가 `build.py`로 사이트 생성 → `check.py`로 광고 규정 점검 → 통과하면 Pages에 배포
- 매일 00:05(KST) 자동 재빌드 → 날짜가 미래인 칼럼은 그날 자동 공개(예약 게시)
- 칼럼마다 이미지 3장(대표 썸네일·핵심 요약 카드·정리표 인포그래픽)을 `images.py`가 자동 생성 → 본문·og:image·이미지 사이트맵에 반영
- 분야별 PDF 가이드북(이혼·형사)을 `ebook.py`가 칼럼·분야 안내로 자동 생성 → /ebook/*.pdf, 칼럼 목록·분야 페이지·sitemap·llms.txt에 링크. 글이 늘면 책도 자동으로 늘어남
- 공개 데이터(양육비 산정기준표·법정 기한·공휴일 규칙, JSON·CSV, CC BY 4.0)는 `data/` → /data/ 로 그대로 복사, llms.txt에 링크. 계산기 수치를 바꾸면 data/ 도 함께 바꿀 것(월간 법령 갱신 작업이 점검). 같은 데이터를 github.com/choy2003-coder/korea-family-criminal-law-data 에도 복사해 둠(이 저장소의 data/ 가 원본)
- 칼럼은 Claude 예약 작업이 주 2회(화·금) 새로 써서 `posts/`에 올립니다

## 페이지 구성
- 세부 분야·법원 안내 페이지: `pages/*.md` (parent: divorce|criminal, order로 순서, updated로 수정일) → `/divorce/<slug>/`, `/criminal/<slug>/`
- 양육비 계산기: `src/calculator.html` (서울가정법원 2021년 산정기준표, 2022.3.1. 시행) → `/tools/child-support-calculator/`
- 법률 기한 계산기: `src/deadline.html` → `/tools/deadline-calculator/?type=키` (민법 157·160·161조, 형소법 66조, 주말·양력 공휴일·대체공휴일 반영, 음력 공휴일 미반영)
- 내 상황 찾기: `src/guide.html` → `/guide/` (질문 트리, 결과 예측 없음)
- 준비서류 체크리스트: `src/checklists.json` → `/checklists/` (체크·인쇄, 저장 없음)
- 변호사 소개: `site.json` profile(자격·경력·언론·언어), person_same_as(다른 공식 채널)
- 상담 문의: `src/contact.html` → `/contact/` (서버 저장 없음, 문자 앱으로 전송)

## 고치는 곳
- 사무소 정보: `site.json`
- 분야 페이지·FAQ: `build.py`
- 칼럼: `posts/YYYY-MM-DD-slug.md` (머리말: title, slug, date, category[이혼|형사], description, summary, faq)
- 디자인: `src/style.css`
- 금지 표현 목록: `check.py`
- 검색 수집: sitemap.xml(이미지 포함)·robots.txt·llms.txt 자동 생성, 배포 후 IndexNow(빙·네이버 등)에 바뀐 주소 자동 전송(site.json indexnow_key)
