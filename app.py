from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import pandas as pd
import io
import base64
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

# データベースファイルのパス
DATABASE = 'instance/data.db'

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_super_secret_key' # セキュリティのため必要

# データベース接続を取得するヘルパー関数
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row # カラム名でアクセスできるようにする
    return conn

# データベースを初期化する（初回実行時のみ）
def init_db():
    conn = get_db_connection()
    # 支出テーブルを作成
    conn.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            amount INTEGER NOT NULL,
            note TEXT
        )
    ''')
    conn.commit()
    conn.close()

# アプリケーション起動時にDBを初期化
with app.app_context():
    init_db()

# --- ルーティング ---

@app.route('/', methods=('GET', 'POST'))
def index():
    conn = get_db_connection()
    if request.method == 'POST':
        # フォームからのデータを受け取り
        date = request.form['date']
        category = request.form['category']
        amount = request.form['amount']
        note = request.form['note']

        # データベースに挿入
        conn.execute('INSERT INTO expenses (date, category, amount, note) VALUES (?, ?, ?, ?)',
                     (date, category, amount, amount))
        conn.commit()
        conn.close()
        return redirect(url_for('index')) # 登録後、メインページにリダイレクト

    # 既存の支出データを取得
    expenses = conn.execute('SELECT * FROM expenses ORDER BY date DESC').fetchall()
    conn.close()
    
    return render_template('index.html', expenses=expenses)


@app.route('/summary')
def summary():
    conn = get_db_connection()
    # データを全て取得
    expenses = conn.execute('SELECT * FROM expenses').fetchall()
    conn.close()

    # 取得したデータをPandas DataFrameに変換
    df = pd.DataFrame(expenses, columns=['id', 'date', 'category', 'amount', 'note'])
    
    # データがない場合はグラフ生成をスキップ
    if df.empty:
        return render_template('summary.html', plot_url=None)

    # 支出データの集計
    category_summary = df.groupby('category')['amount'].sum().sort_values(ascending=False)
    
    # Matplotlibで円グラフを生成
    fig = Figure(figsize=(6, 6))
    ax = fig.add_subplot(111)
    
    # 円グラフの描画
    ax.pie(category_summary, labels=category_summary.index, autopct='%1.1f%%', startangle=90)
    ax.set_title("支出カテゴリ別構成比")
    
    # グラフを画像としてメモリに保存（Base64エンコードしてHTMLに渡すため）
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    data = base64.b64encode(buf.getbuffer()).decode("ascii")

    return render_template('summary.html', plot_url=f"data:image/png;base64,{data}")


if __name__ == '__main__':
    app.run(debug=True)