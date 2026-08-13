@echo off
rem 初始化数据库：建库 + alembic 迁移
cd /d "%~dp0.."
python scripts\init_db.py
if errorlevel 1 pause
