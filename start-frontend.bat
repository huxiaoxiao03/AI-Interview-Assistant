@echo off
rem 启动前端 (Vite dev server) —— http://127.0.0.1:5173
cd /d "%~dp0frontend"
if not exist node_modules (
    echo 首次运行，安装依赖...
    call npm install
)
call npm run dev
pause
