---
name: ac-to-test
description: BACKLOG.md의 AC 항목을 pytest-playwright 테스트 코드로 변환하고 실제 실행 가능한 QA 흐름으로 연결할 때 자동 사용
---

## Instructions

1. 테스트 파일 상단에 반드시 포함:

```python
import os
from dotenv import load_dotenv
from playwright.sync_api import Page, expect
load_dotenv()
BASE_URL = os.getenv("BASE_URL", "http://localhost:5000")
```

2. AC 유형별 `expect(...)` 단언:
   - URL 이동 → `expect(page).to_have_url(...)`
   - 텍스트 노출 → `expect(page.get_by_text(...)).to_be_visible()`
   - 텍스트 미노출 → `expect(page.get_by_text(...)).not_to_be_visible()`
   - 요소 상태 → `expect(locator).to_be_disabled()` / `to_be_enabled()`
   - 요소 노출/숨김 → `expect(locator).to_be_visible()` / `to_be_hidden()`

3. locator 우선순위: `get_by_role` > `get_by_label` > `get_by_test_id` > `get_by_text`

4. 파일명: `tests\test_{us_id}.py`. 각 테스트는 독립 실행 가능해야 한다.

5. 비밀번호 확인 모달(또는 인라인 폼) 처리:
   - 수정·삭제 시 비밀번호 입력 폼이 나타나면 `page.get_by_label("비밀번호")` 등으로 입력
   - 모달이면 `page.get_by_role("dialog")` 내부에서 locator 탐색

6. 테스트 데이터 격리:
   - 각 테스트 함수는 글 작성(POST)으로 시작해 자신이 만든 글 ID를 사용한다
   - 테스트 종료 후 삭제하거나, 별도 fixture로 정리한다

## 예시 — US-03 글 작성 (AC-03.2)

```python
def test_ac_03_2_create_post_redirects_to_detail(page: Page):
    page.goto(f"{BASE_URL}/posts/new")
    page.get_by_label("제목").fill("테스트 글 제목")
    page.get_by_label("내용").fill("테스트 내용입니다.")
    page.get_by_label("비밀번호").fill("test1234")
    page.get_by_role("button", name="등록").click()
    expect(page).to_have_url(re.compile(r"/posts/\d+"))
```

## 예시 — US-04 비밀번호 불일치 (AC-04.4)

```python
def test_ac_04_4_wrong_password_shows_error(page: Page):
    # 글 먼저 작성
    page.goto(f"{BASE_URL}/posts/new")
    page.get_by_label("제목").fill("수정 테스트 글")
    page.get_by_label("내용").fill("내용")
    page.get_by_label("비밀번호").fill("correct_pw")
    page.get_by_role("button", name="등록").click()

    # 잘못된 비밀번호로 수정 시도
    page.get_by_role("button", name="수정").click()
    page.get_by_label("비밀번호").fill("wrong_pw")
    page.get_by_role("button", name="확인").click()
    expect(page.get_by_text("비밀번호가 올바르지 않습니다")).to_be_visible()
```

## Constraints

- AC에 URL / 텍스트 / 요소 상태 기준이 없으면 질문한다
- CSS 셀렉터 임의 추측 금지 — 사용 시 반드시 ⚠️ 주석 명시
- playwright UI 단언 시 `assert` / `is_visible()` 직접 사용 금지 — 반드시 `expect()` 사용
- 파일시스템 / JSON 검증 등 playwright 범위 밖은 `assert` 허용
- 생성 후 실행 명령까지 제안한다:
  `cmd /c ".venv\Scripts\python -m pytest tests\test_{us_id}.py -v"`
