import os
from datetime import datetime
import pytz
from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import case, func

# ===== アプリ設定 =====
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")

# Render で永続ディスクを /opt/data にマウントする前提
DB_PATH = os.environ.get("DATABASE_URL")
if not DB_PATH:
    # Render では /opt/data にディスクをマウントするのが推奨
    if os.path.isdir("/opt/data"):
        DB_PATH = "sqlite:////opt/data/tasker.db"
    else:
        DB_PATH = "sqlite:///tasker.db"

app.config["SQLALCHEMY_DATABASE_URI"] = DB_PATH
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

JST = pytz.timezone("Asia/Tokyo")

# ===== モデル =====
class Category(db.Model):
    __tablename__ = "categories"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), unique=True, nullable=False)

    def __repr__(self):
        return f"<Category {self.name}>"


class Task(db.Model):
    __tablename__ = "tasks"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    due_at = db.Column(db.DateTime, nullable=False)  # JST基準で保存（簡易実装）
    priority = db.Column(db.String(1), nullable=False)  # 'A' | 'B' | 'C'
    completed = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, server_default=func.now(), nullable=False)
    updated_at = db.Column(db.DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    category = db.relationship("Category", backref=db.backref("tasks", lazy=True))

    def __repr__(self):
        return f"<Task {self.name} ({self.priority})>"


# 初回起動時にテーブル作成
with app.app_context():
    db.create_all()


# ===== ユーティリティ =====
def priority_case():
    # 'A' が最優先、次に 'B'、'C'
    return case((Task.priority == 'A', 1),
                (Task.priority == 'B', 2),
                else_=3)


def parse_datetime_local(dt_str: str) -> datetime:
    """
    HTML の <input type="datetime-local"> からの文字列（例: '2025-08-30T21:30'）を
    JST の datetime として解釈して返します。
    """
    # naive で受け取り、JST を付与した aware にしてから naive に戻す（DB は naive として保存）
    naive = datetime.strptime(dt_str, "%Y-%m-%dT%H:%M")
    aware = JST.localize(naive)
    # DB には簡易実装として JST の naive で保存（表示も JST）
    return aware.replace(tzinfo=None)


def jst_now_naive() -> datetime:
    return datetime.now(JST).replace(tzinfo=None)


# ===== ルーティング =====
@app.route("/", methods=["GET"])
def index():
    # 未完了タスクを優先度 -> 期限 の順で表示
    tasks = (Task.query
             .filter_by(completed=False)
             .order_by(priority_case(), Task.due_at.asc(), Task.id.asc())
             .all())

    # 期限超過判定用に現在時刻（JST）を取得
    now = jst_now_naive()

    # 既存カテゴリ一覧（新規作成しやすいように datalist 用）
    categories = Category.query.order_by(Category.name.asc()).all()

    return render_template("index.html", tasks=tasks, categories=categories, now=now)


@app.route("/all", methods=["GET"])
def all_tasks():
    # すべてのタスクを表示（管理用）
    tasks = (Task.query
             .order_by(priority_case(), Task.completed.asc(), Task.due_at.asc(), Task.id.asc())
             .all())
    categories = Category.query.order_by(Category.name.asc()).all()
    now = jst_now_naive()
    return render_template("all.html", tasks=tasks, categories=categories, now=now)


@app.route("/add", methods=["POST"])
def add_task():
    category_name = request.form.get("category_name", "").strip()
    task_name = request.form.get("task_name", "").strip()
    due_raw = request.form.get("due_at")
    priority = request.form.get("priority")

    if not (category_name and task_name and due_raw and priority in {"A", "B", "C"}):
        flash("入力に不足があります。すべての項目を正しく入力してください。", "error")
        return redirect(url_for("index"))

    # カテゴリがなければ自動作成
    category = Category.query.filter_by(name=category_name).first()
    if category is None:
        category = Category(name=category_name)
        db.session.add(category)
        db.session.flush()  # id を取得

    due_at = parse_datetime_local(due_raw)

    task = Task(
        name=task_name,
        due_at=due_at,
        priority=priority,
        category=category
    )
    db.session.add(task)
    db.session.commit()
    flash("タスクを追加しました。", "success")
    return redirect(url_for("index"))


@app.route("/toggle/<int:task_id>", methods=["POST"])
def toggle_task(task_id: int):
    task = Task.query.get_or_404(task_id)
    # true/false どちらでもトグル可能に
    task.completed = not task.completed
    db.session.commit()
    return jsonify({"ok": True, "completed": task.completed})


@app.template_filter("format_dt")
def format_dt(dt: datetime) -> str:
    # JST の naive として保存しているため、そのまま表示
    return dt.strftime("%Y-%m-%d (%a) %H:%M")


if __name__ == "__main__":
    # ローカル実行用
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
