# RULES

## 에이전트 행동 규칙 (고정, 모든 프로젝트 공통)

- 모호한 요구사항은 추정하지 않고 질문한다
- 변경 후 검증 결과를 기록으로 남긴다
- 명시된 기능 외 임의 확장하지 않는다

## 프로젝트 규칙 (개별)

### 금지 [PROHIBITIONS]

- 회원가입·로그인·OAuth 기능 추가 금지 (Scope Out)
- 댓글·대댓글 기능 추가 금지 (Scope Out)
- 카테고리·다중 게시판 기능 추가 금지 (Scope Out)
- 파일·이미지 첨부 기능 추가 금지 (Scope Out)
- 검색·태그·좋아요 기능 추가 금지 (Scope Out)
- 관리자 페이지·신고·차단 기능 추가 금지 (Scope Out)
- 비밀번호 평문(raw text) DB 저장 금지 — 반드시 해시(werkzeug.security 등) 사용

### 코드 규칙 [CODE_RULES]

- 파일 1개 = 라우트(화면) 1개 원칙 (app.py 하나에 모두 집어넣지 않음)
- 함수 이름은 반드시 동사로 시작한다 (예: `get_posts`, `create_post`, `delete_post`)
- 템플릿 파일 이름은 라우트 URL 구조와 일치시킨다 (예: `/posts/new` → `posts/new.html`)

### 검증 게이트 [GATES]

- 모든 BACKLOG AC 항목이 pytest-playwright 테스트로 통과되어야 한다
- 코드의 색상·폰트·간격은 DESIGN.md의 토큰만 사용한다 (임의 색상 코드 직접 사용 금지)

### 외부 의존성 [DEPENDENCIES]

- 실행 환경: Windows CMD, Python 3.x, Flask, SQLite
- 가상환경: `.venv\Scripts\python` 직접 경로만 사용 (`activate` 금지)
- 외부 API·결제·인증 서비스 연동 없음 — 로컬 SQLite DB 전용
