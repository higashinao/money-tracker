# setup_db.py

from app import init_db
from flask import Flask

# Flaskアプリケーションのインスタンスを生成
app = Flask(__name__)

# DB初期化処理を実行
with app.app_context():
    init_db()

print("✅ データベース (instance/data.db) の初期化が完了しました。")