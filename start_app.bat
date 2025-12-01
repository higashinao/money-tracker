@echo off
REM 仮想環境を使用している場合は、以下の行を有効にして環境をアクティベートしてください
REM call venv\Scripts\activate

echo Flaskアプリケーションを起動します...
start http://127.0.0.1:5000 
python app.py