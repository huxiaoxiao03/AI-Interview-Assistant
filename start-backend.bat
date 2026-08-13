@echo off
rem 启动后端 (FastAPI) —— 请先执行 init_db.bat 初始化数据库
cd /d "%~dp0backend"
echo [1/2] 初始化数据库...
call python scripts\init_db.py
echo [2/2] 启动后端 http://127.0.0.1:8000/docs
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
pause
