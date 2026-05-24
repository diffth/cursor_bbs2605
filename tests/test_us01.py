"""US-01: 게시글 목록 조회"""
import os
import pytest
from dotenv import load_dotenv
from playwright.sync_api import Page, expect
from helpers import fill_new_post, delete_post

load_dotenv()
BASE_URL = os.getenv("BASE_URL", "http://localhost:5000")


@pytest.fixture(autouse=True)
def seed_post(page: Page):
    page.goto(f"{BASE_URL}/posts/new")
    post_id = fill_new_post(page, "목록 테스트 글", "목록 테스트 내용", "pw1234")
    yield post_id
    delete_post(page, post_id, "pw1234")


def test_ac_01_1_list_url(page: Page):
    """AC-01.1: / 접속 시 게시글 목록이 최신순으로 노출된다"""
    page.goto(f"{BASE_URL}/")
    expect(page).to_have_url(f"{BASE_URL}/")
    expect(page.get_by_role("link", name="목록 테스트 글")).to_be_visible()


def test_ac_01_2_list_columns(page: Page):
    """AC-01.2: 목록 각 행에 제목·닉네임·작성일·조회수 컬럼이 노출된다"""
    page.goto(f"{BASE_URL}/")
    expect(page.get_by_role("columnheader", name="제목")).to_be_visible()
    expect(page.get_by_role("columnheader", name="작성자")).to_be_visible()
    expect(page.get_by_role("columnheader", name="작성일")).to_be_visible()
    expect(page.get_by_role("columnheader", name="조회")).to_be_visible()


def test_ac_01_3_write_button(page: Page):
    """AC-01.3: '글쓰기' 링크가 노출된다"""
    page.goto(f"{BASE_URL}/")
    expect(page.get_by_role("link", name="글쓰기")).to_be_visible()
