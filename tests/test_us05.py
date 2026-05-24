"""US-05: 게시글 삭제"""
import os
import re
import pytest
from dotenv import load_dotenv
from playwright.sync_api import Page, expect
from helpers import fill_new_post

load_dotenv()
BASE_URL = os.getenv("BASE_URL", "http://localhost:5000")


@pytest.fixture()
def post_id(page: Page):
    page.goto(f"{BASE_URL}/posts/new")
    pid = fill_new_post(page, "삭제 테스트 글", "삭제 테스트 내용", "del_pw")
    return pid


def test_ac_05_1_delete_redirects_to_list(page: Page, post_id):
    """AC-05.1: 올바른 비밀번호로 삭제 후 URL이 /로 변경된다"""
    page.goto(f"{BASE_URL}/posts/{post_id}")
    page.get_by_role("button", name="삭제").click()
    page.locator("#modal-delete").get_by_role("textbox").fill("del_pw")
    page.locator("#modal-delete").get_by_role("button", name="삭제 확인").click()
    expect(page).to_have_url(f"{BASE_URL}/")


def test_ac_05_2_deleted_post_gone(page: Page, post_id):
    """AC-05.2: 삭제 후 목록에 해당 게시글이 노출되지 않는다"""
    page.goto(f"{BASE_URL}/posts/{post_id}")
    page.get_by_role("button", name="삭제").click()
    page.locator("#modal-delete").get_by_role("textbox").fill("del_pw")
    page.locator("#modal-delete").get_by_role("button", name="삭제 확인").click()
    expect(page).to_have_url(f"{BASE_URL}/")
    # 삭제된 특정 post_id의 링크가 없는지 확인
    expect(page.locator(f"a[href='/posts/{post_id}']")).not_to_be_visible()


def test_ac_05_3_wrong_pw_shows_error(page: Page, post_id):
    """AC-05.3: 잘못된 비밀번호 입력 시 오류 메시지가 노출된다"""
    page.goto(f"{BASE_URL}/posts/{post_id}")
    page.get_by_role("button", name="삭제").click()
    page.locator("#modal-delete").get_by_role("textbox").fill("wrong_pw")
    page.locator("#modal-delete").get_by_role("button", name="삭제 확인").click()
    expect(page.get_by_text("비밀번호가 올바르지 않습니다.")).to_be_visible()
    # 정리
    page.get_by_role("button", name="삭제").click()
    page.locator("#modal-delete").get_by_role("textbox").fill("del_pw")
    page.locator("#modal-delete").get_by_role("button", name="삭제 확인").click()
