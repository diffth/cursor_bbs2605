# RUN-BACKLOG

description: Phase 0(가상환경) 이후 Phase 1~4로 문서 분석 → 구현 → 체크리스트 → QA·최종 보고까지 완료한다.
실행 환경: Windows CMD

---

## 🚨 Phase 0 — 가상환경 구축 (절대 생략 불가 / 가장 먼저 실행)

> activate.bat 사용 금지. 모든 명령은 `.venv\Scripts\python` 직접 경로로만 실행한다.
> 에이전트가 셸 명령 실행 시 `cmd /c`로 감싸서 실행한다.

0-1. `setup.bat`가 없으면 아래 내용으로 즉시 생성한다.

```bat
@echo off
if exist .venv (
    echo [INFO] 기존 .venv 사용
    goto install_step
)
echo [1/4] 가상환경 생성 중...
python -m venv .venv
if errorlevel 1 (echo [ERROR] 가상환경 생성 실패. & pause & exit /b 1)
:install_step
echo [2/4] pip 업그레이드 중...
.venv\Scripts\python -m pip install --upgrade pip
if errorlevel 1 (echo [ERROR] pip 업그레이드 실패. & pause & exit /b 1)
echo [3/4] 패키지 설치 중...
.venv\Scripts\python -m pip install pytest pytest-playwright python-dotenv flask werkzeug
if errorlevel 1 (echo [ERROR] 패키지 설치 실패. & pause & exit /b 1)
echo [4/4] Playwright 설치 중...
.venv\Scripts\python -m playwright install chromium
if errorlevel 1 (echo [ERROR] Playwright 설치 실패. & pause & exit /b 1)
echo. & echo 세팅 완료.
echo   앱 실행  : .venv\Scripts\python app.py
echo   테스트   : .venv\Scripts\python -m pytest tests\ -v
pause
```

0-2. `setup.bat` 실행

0-3. 설치 검증 후 Phase 1 진행:
     `cmd /c ".venv\Scripts\python -c \"import flask, pytest, werkzeug; print('OK')\""`
     실패 시 .venv 삭제 후 재시도

이후 모든 명령 규칙:

| 용도 | 명령 |
|---|---|
| Python / pip / pytest / playwright | `.venv\Scripts\python` / `-m pip` / `-m pytest` / `-m playwright` |
| 앱 실행 | `.venv\Scripts\python app.py` |

---

## Phase 1 — 문서 분석

1. `docs\PRD.md`, `DESIGN.md`, `docs\RULES.md`, `docs\BACKLOG.md` 읽기
2. `.agent\rules\RULES.md`와 ac-to-test SKILL 로드
3. US 목록 / AC 파악 및 구현 순서 확정

   구현 순서 (의존성 기반):
   - US-03 (게시글 작성) → US-01 (목록 조회) → US-02 (상세 조회) → US-04 (수정) → US-05 (삭제)

4. 모호한 부분은 사용자에게 질문

---

## Phase 2 — 구현

5. US를 순서대로 하나씩 구현. `docs\RULES.md` 준수.

   **DESIGN.md 토큰 사용 원칙** (RULES [GATES] 항목):
   - 배경색: `#FCFAF7` (colors.background)
   - 본문 텍스트: `#423D38` (colors.on-background)
   - 주요 버튼: `#FE6E00` (colors.primary) / 텍스트: `#FFFFFF` (colors.on-primary)
   - 카드/테이블 배경: `#F3F4F6` (colors.surface)
   - 보조 텍스트: `#797067` (colors.on-surface-muted)
   - 오류: `#FB2C36` (colors.danger)
   - 기본 모서리: `8px` (rounded.md)
   - 폰트: `ui-sans-serif, system-ui, sans-serif`
   - 임의 색상 코드 직접 사용 금지

   **비밀번호 처리**:
   - `werkzeug.security.generate_password_hash` / `check_password_hash` 사용
   - 비밀번호 평문 DB 저장 금지

   **DB 스키마 (SQLite)**:
   ```sql
   CREATE TABLE post (
       id INTEGER PRIMARY KEY AUTOINCREMENT,
       title TEXT NOT NULL,
       content TEXT NOT NULL,
       nickname TEXT NOT NULL DEFAULT '익명',
       password_hash TEXT NOT NULL,
       view_count INTEGER NOT NULL DEFAULT 0,
       created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
       updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
   );
   ```

6. 전체 완료 전 Phase 3 진입 금지

---

## Phase 3 — 자체 체크리스트 점검

7. 모든 US 구현 여부 / AC 조건 충족 여부 / RULES 위반 없음 / 앱 정상 실행 / 페이지 흐름 점검
8. DESIGN.md 토큰 게이트 점검 (임의 색상 코드 사용 여부 전수 확인)
9. 비밀번호 해시 저장 여부 확인
10. 미통과 항목 수정 후 재점검 — 전체 통과 후 Phase 4 진입

---

## Phase 4 — QA 자동 실행

11. 앱 실행 확인 (미실행 시 별도 CMD 창에서 `.venv\Scripts\python app.py` 요청)
12. AC 기준으로 `tests\test_{us_id}.py` 생성 (ac-to-test SKILL 참조)
    - `tests\test_us01.py` (목록 조회)
    - `tests\test_us02.py` (상세 조회)
    - `tests\test_us03.py` (작성)
    - `tests\test_us04.py` (수정)
    - `tests\test_us05.py` (삭제)
13. `cmd /c ".venv\Scripts\python -m pytest tests\ -v --tb=short --tracing=retain-on-failure --screenshot=only-on-failure"`
14. 실패 시 수정 후 재실행 (통과할 때까지 반복)
15. 브라우저 디버그: `cmd /c "set PWDEBUG=1 && .venv\Scripts\python -m pytest -s tests\test_{us_id}.py"`
16. 전체 통과 후 `docs\BACKLOG.md` AC → `[x]`, US → 🟢 완료
17. 최종 보고: 실행 명령 / 통과·실패 목록 / 남은 리스크
