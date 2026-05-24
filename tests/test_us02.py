"""US-02: 게시글 상세 조회"""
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
    pid = fill_new_post(page, "상세 테스트 글", "상세 테스트 내용입니다.", "pw1234")
    yield pid
    delete_post(page, pid, "pw1234")


def test_ac_02_1_detail_url(page: Page, post_id):
    """AC-02.1: 목록에서 클릭 시 URL이 /posts/{id}로 변경된다"""
    page.goto(f"{BASE_URL}/")
    page.get_by_role("link", name="상세 테스트 글").click()
    expect(page).to_have_url(re.compile(rf"{re.escape(BASE_URL)}/posts/{post_id}"))


def test_ac_02_2_detail_content(page: Page, post_id):
    """AC-02.2: 제목과 본문이 화면에 노출된다"""
    page.goto(f"{BASE_URL}/posts/{post_id}")
    expect(page.get_by_text("상세 테스트 글")).to_be_visible()
    expect(page.get_by_text("상세 테스트 내용입니다.")).to_be_visible()


def test_ac_02_3_action_buttons(page: Page, post_id):
    """AC-02.3: 수정, 삭제, 목록 버튼이 노출된다"""
    page.goto(f"{BASE_URL}/posts/{post_id}")
    expect(page.get_by_role("button", name="수정")).to_be_visible()
    expect(page.get_by_role("button", name="삭제")).to_be_visible()
    expect(page.get_by_role("link", name="목록")).to_be_visible()


def test_ac_02_4_view_count(page: Page, post_id):
    """AC-02.4: 상세 진입 시 조회수가 1 증가한다"""
    page.goto(f"{BASE_URL}/posts/{post_id}")
    count1 = int(page.locator(".post-meta span", has_text="조회:").text_content().split(":")[-1].strip())
    page.goto(f"{BASE_URL}/posts/{post_id}")
    count2 = int(page.locator(".post-meta span", has_text="조회:").text_content().split(":")[-1].strip())
    assert count2 == count1 + 1
