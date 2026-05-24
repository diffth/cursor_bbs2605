import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, g, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-bbs2605")

DATABASE = os.path.join(os.path.dirname(__file__), "bbs.db")
PER_PAGE = 10


# ── DB 헬퍼 ────────────────────────────────────────────────────────────────

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE, detect_types=sqlite3.PARSE_DECLTYPES)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DATABASE)
    db.execute("""
        CREATE TABLE IF NOT EXISTS post (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            title        TEXT    NOT NULL,
            content      TEXT    NOT NULL,
            nickname     TEXT    NOT NULL DEFAULT '익명',
            password_hash TEXT   NOT NULL,
            view_count   INTEGER NOT NULL DEFAULT 0,
            created_at   TEXT    NOT NULL,
            updated_at   TEXT    NOT NULL
        )
    """)
    db.commit()
    db.close()


# ── US-01 : 게시글 목록 조회  GET / ────────────────────────────────────────

@app.route("/")
def get_posts():
    db = get_db()
    page = request.args.get("page", 1, type=int)
    offset = (page - 1) * PER_PAGE

    total = db.execute("SELECT COUNT(*) FROM post").fetchone()[0]
    posts = db.execute(
        "SELECT id, title, nickname, created_at, view_count FROM post "
        "ORDER BY id DESC LIMIT ? OFFSET ?",
        (PER_PAGE, offset),
    ).fetchall()

    total_pages = (total + PER_PAGE - 1) // PER_PAGE
    return render_template(
        "index.html",
        posts=posts,
        page=page,
        total_pages=total_pages,
    )


# ── US-02 : 게시글 상세 조회  GET /posts/<id> ──────────────────────────────

@app.route("/posts/<int:post_id>")
def get_post(post_id):
    db = get_db()
    db.execute("UPDATE post SET view_count = view_count + 1 WHERE id = ?", (post_id,))
    db.commit()
    post = db.execute("SELECT * FROM post WHERE id = ?", (post_id,)).fetchone()
    if post is None:
        return render_template("404.html"), 404
    return render_template("posts/detail.html", post=post)


# ── US-03 : 게시글 작성  GET|POST /posts/new ──────────────────────────────

@app.route("/posts/new", methods=["GET", "POST"])
def create_post():
    errors = {}
    form = {}

    if request.method == "POST":
        form["title"] = request.form.get("title", "").strip()
        form["content"] = request.form.get("content", "").strip()
        form["nickname"] = request.form.get("nickname", "").strip() or "익명"
        password = request.form.get("password", "").strip()

        if not form["title"]:
            errors["title"] = "제목을 입력해주세요."
        if not form["content"]:
            errors["content"] = "내용을 입력해주세요."
        if not password:
            errors["password"] = "비밀번호를 입력해주세요."

        if not errors:
            db = get_db()
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cur = db.execute(
                "INSERT INTO post (title, content, nickname, password_hash, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    form["title"],
                    form["content"],
                    form["nickname"],
                    generate_password_hash(password),
                    now,
                    now,
                ),
            )
            db.commit()
            return redirect(url_for("get_post", post_id=cur.lastrowid))

    return render_template("posts/new.html", errors=errors, form=form)


# ── US-04 : 게시글 수정  GET|POST /posts/<id>/edit ────────────────────────

@app.route("/posts/<int:post_id>/edit", methods=["GET", "POST"])
def edit_post(post_id):
    db = get_db()
    post = db.execute("SELECT * FROM post WHERE id = ?", (post_id,)).fetchone()
    if post is None:
        return render_template("404.html"), 404

    errors = {}

    if request.method == "POST":
        action = request.form.get("action")
        password = request.form.get("password", "").strip()

        if action == "verify":
            if not check_password_hash(post["password_hash"], password):
                errors["password"] = "비밀번호가 올바르지 않습니다."
                return render_template("posts/edit.html", post=post, errors=errors, verified=False)
            return render_template("posts/edit.html", post=post, errors=errors, verified=True, verified_pw=password)

        if action == "save":
            title = request.form.get("title", "").strip()
            content = request.form.get("content", "").strip()
            nickname = request.form.get("nickname", "").strip() or "익명"
            verify_pw = request.form.get("verified_pw", "").strip()

            if not check_password_hash(post["password_hash"], verify_pw):
                errors["password"] = "비밀번호가 올바르지 않습니다."
                return render_template("posts/edit.html", post=post, errors=errors, verified=False)

            if not title:
                errors["title"] = "제목을 입력해주세요."
            if not content:
                errors["content"] = "내용을 입력해주세요."

            if not errors:
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                db.execute(
                    "UPDATE post SET title=?, content=?, nickname=?, updated_at=? WHERE id=?",
                    (title, content, nickname, now, post_id),
                )
                db.commit()
                return redirect(url_for("get_post", post_id=post_id))

    return render_template("posts/edit.html", post=post, errors=errors, verified=False)


# ── US-05 : 게시글 삭제  POST /posts/<id>/delete ──────────────────────────

@app.route("/posts/<int:post_id>/delete", methods=["POST"])
def delete_post(post_id):
    db = get_db()
    post = db.execute("SELECT * FROM post WHERE id = ?", (post_id,)).fetchone()
    if post is None:
        return render_template("404.html"), 404

    password = request.form.get("password", "").strip()
    if not check_password_hash(post["password_hash"], password):
        flash("비밀번호가 올바르지 않습니다.")
        return redirect(url_for("get_post", post_id=post_id))

    db.execute("DELETE FROM post WHERE id = ?", (post_id,))
    db.commit()
    return redirect(url_for("get_posts"))


# ── 진입점 ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
