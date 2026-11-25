@echo off
echo ========================================
echo 数据库初始化脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到Python
    echo 尝试使用 py 命令...
    py --version >nul 2>&1
    if %errorlevel% neq 0 (
        echo [错误] 未检测到Python，请先安装Python
        pause
        exit /b 1
    ) else (
        set PYTHON_CMD=py
    )
) else (
    set PYTHON_CMD=python
)

echo 使用命令: %PYTHON_CMD%
echo.

REM 执行初始化脚本
%PYTHON_CMD% init_db.py

if %errorlevel% neq 0 (
    echo.
    echo [错误] 数据库初始化失败
    pause
    exit /b 1
)

echo.
pause







