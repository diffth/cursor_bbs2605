"""공통 헬퍼: 글 작성 + 정리"""
import re
from playwright.sync_api import Page


def fill_new_post(page: Page, title: str, content: str, password: str, nickname: str = "") -> str:
    """글 작성 폼을 채우고 등록 후 post_id를 반환한다."""
    page.get_by_placeholder("제목을 입력하세요").fill(title)
    page.get_by_placeholder("내용을 입력하세요").fill(content)
    if nickname:
        page.get_by_placeholder("미입력 시 '익명'으로 표시됩니다").fill(nickname)
    page.get_by_placeholder("수정·삭제 시 사용할 비밀번호").fill(password)
    page.get_by_role("button", name="등록").click()
    page.wait_for_url(re.compile(r"/posts/\d+"))
    return re.search(r"/posts/(\d+)", page.url).group(1)


def delete_post(page: Page, post_id: str, password: str) -> None:
    """상세 페이지에서 글을 삭제한다."""
    page.goto(f"http://localhost:5000/posts/{post_id}")
    page.get_by_role("button", name="삭제").click()
    page.locator("#modal-delete").get_by_role("textbox").fill(password)
    page.locator("#modal-delete").get_by_role("button", name="삭제 확인").click()
