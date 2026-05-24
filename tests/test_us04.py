"""US-04: 게시글 수정"""
import os
import re
import pytest
from dotenv import load_dotenv
from playwright.sync_api import Page, expect
from helpers import fill_new_post, delete_post

load_dotenv()
BASE_URL = os.getenv("BASE_URL", "http://localhost:5000")


@pytest.fixture()
def post_id(page: Page):
    page.goto(f"{BASE_URL}/posts/new")
    pid = fill_new_post(page, "수정 전 제목", "수정 전 내용", "correct_pw")
    yield pid
    delete_post(page, pid, "correct_pw")


def test_ac_04_1_correct_pw_goes_to_edit(page: Page, post_id):
    """AC-04.1: 올바른 비밀번호 입력 후 수정 확인 시 URL이 /posts/{id}/edit로 변경된다"""
    page.goto(f"{BASE_URL}/posts/{post_id}")
    page.get_by_role("button", name="수정").click()
    # 수정 모달의 비밀번호 필드 (#edit-pw)
    page.locator("#modal-edit").get_by_role("textbox").fill("correct_pw")
    page.locator("#modal-edit").get_by_role("button", name="확인").click()
    expect(page).to_have_url(re.compile(rf"{re.escape(BASE_URL)}/posts/{post_id}/edit"))


def test_ac_04_2_edit_prefilled(page: Page, post_id):
    """AC-04.2: 수정 화면에 기존 제목·내용이 미리 채워져 있다"""
    page.goto(f"{BASE_URL}/posts/{post_id}/edit")
    page.get_by_placeholder("작성 시 입력한 비밀번호").fill("correct_pw")
    page.get_by_role("button", name="확인").click()
    expect(page.locator("input[name='title']")).to_have_value("수정 전 제목")
    expect(page.locator("textarea[name='content']")).to_have_value("수정 전 내용")


def test_ac_04_3_save_redirects_to_detail(page: Page, post_id):
    """AC-04.3: 수정 저장 후 URL이 /posts/{id}로 변경된다"""
    page.goto(f"{BASE_URL}/posts/{post_id}/edit")
    page.get_by_placeholder("작성 시 입력한 비밀번호").fill("correct_pw")
    page.get_by_role("button", name="확인").click()
    page.locator("input[name='title']").wait_for()
    page.locator("input[name='title']").fill("수정 후 제목")
    page.get_by_role("button", name="저장").click()
    expect(page).to_have_url(re.compile(rf"{re.escape(BASE_URL)}/posts/{post_id}$"))
    expect(page.get_by_text("수정 후 제목")).to_be_visible()


def test_ac_04_4_wrong_pw_shows_error(page: Page, post_id):
    """AC-04.4: 잘못된 비밀번호 입력 시 오류 메시지가 노출된다"""
    page.goto(f"{BASE_URL}/posts/{post_id}")
    page.get_by_role("button", name="수정").click()
    page.locator("#modal-edit").get_by_role("textbox").fill("wrong_pw")
    page.locator("#modal-edit").get_by_role("button", name="확인").click()
    expect(page.get_by_text("비밀번호가 올바르지 않습니다.")).to_be_visible()
