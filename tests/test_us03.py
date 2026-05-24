"""US-03: 게시글 작성"""
import os
import re
import pytest
from dotenv import load_dotenv
from playwright.sync_api import Page, expect
from helpers import fill_new_post, delete_post

load_dotenv()
BASE_URL = os.getenv("BASE_URL", "http://localhost:5000")


def test_ac_03_1_form_fields(page: Page):
    """AC-03.1: /posts/new 접속 시 입력 필드가 노출된다"""
    page.goto(f"{BASE_URL}/posts/new")
    expect(page.get_by_placeholder("제목을 입력하세요")).to_be_visible()
    expect(page.get_by_placeholder("내용을 입력하세요")).to_be_visible()
    expect(page.get_by_placeholder("미입력 시 '익명'으로 표시됩니다")).to_be_visible()
    expect(page.get_by_placeholder("수정·삭제 시 사용할 비밀번호")).to_be_visible()


def test_ac_03_2_create_redirects(page: Page):
    """AC-03.2: 등록 후 URL이 /posts/{id}로 변경된다"""
    page.goto(f"{BASE_URL}/posts/new")
    post_id = fill_new_post(page, "등록 테스트 글", "등록 내용", "pw1234")
    expect(page).to_have_url(re.compile(rf"{re.escape(BASE_URL)}/posts/\d+"))
    delete_post(page, post_id, "pw1234")


def test_ac_03_3_anonymous_nickname(page: Page):
    """AC-03.3: 닉네임 미입력 시 목록에 '익명'이 노출된다"""
    page.goto(f"{BASE_URL}/posts/new")
    post_id = fill_new_post(page, "익명 테스트 글", "익명 내용", "pw1234")
    page.goto(f"{BASE_URL}/")
    # 방금 작성한 글의 행에서 닉네임 셀(3번째 td) 확인
    row = page.locator(f"tr", has=page.locator(f"a[href='/posts/{post_id}']"))
    expect(row.locator("td").nth(2)).to_have_text("익명")
    delete_post(page, post_id, "pw1234")


def test_ac_03_4_title_required(page: Page):
    """AC-03.4: 제목 미입력 시 오류 메시지가 노출된다"""
    page.goto(f"{BASE_URL}/posts/new")
    page.get_by_placeholder("내용을 입력하세요").fill("내용만")
    page.get_by_placeholder("수정·삭제 시 사용할 비밀번호").fill("pw1234")
    page.get_by_role("button", name="등록").click()
    expect(page.get_by_text("제목을 입력해주세요.")).to_be_visible()


def test_ac_03_5_password_required(page: Page):
    """AC-03.5: 비밀번호 미입력 시 오류 메시지가 노출된다"""
    page.goto(f"{BASE_URL}/posts/new")
    page.get_by_placeholder("제목을 입력하세요").fill("제목만")
    page.get_by_placeholder("내용을 입력하세요").fill("내용")
    page.get_by_role("button", name="등록").click()
    expect(page.get_by_text("비밀번호를 입력해주세요.")).to_be_visible()
