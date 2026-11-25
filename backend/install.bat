@echo off
echo ========================================
echo 天气系统 - 后端依赖安装脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到Python，请先安装Python
    echo 下载地址: https://www.python.org/downloads/
    echo.
    echo 尝试使用 py 命令...
    py --version >nul 2>&1
    if %errorlevel% neq 0 (
        echo [错误] 未检测到Python，请安装Python并添加到PATH
        pause
        exit /b 1
    ) else (
        set PYTHON_CMD=py
        echo [成功] 使用 py 命令
    )
) else (
    set PYTHON_CMD=python
    echo [成功] 检测到Python
)

echo.
echo 当前Python版本:
%PYTHON_CMD% --version
echo.

REM 检查pip是否可用
%PYTHON_CMD% -m pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] pip不可用，尝试安装pip...
    %PYTHON_CMD% -m ensurepip --upgrade
)

echo.
echo ========================================
echo 开始安装依赖包...
echo ========================================
echo.

REM 升级pip
echo [1/3] 升级pip...
%PYTHON_CMD% -m pip install --upgrade pip

echo.
echo [2/3] 安装项目依赖...
%PYTHON_CMD% -m pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo.
    echo [警告] 部分依赖安装失败
    echo 如果mysqlclient安装失败，请参考INSTALL.md中的说明
    echo.
) else (
    echo.
    echo [成功] 所有依赖安装完成！
    echo.
)

echo [3/3] 检查安装结果...
%PYTHON_CMD% -m pip list | findstr Django

echo.
echo ========================================
echo 安装完成！
echo ========================================
echo.
echo 下一步：
echo 1. 配置数据库连接（编辑 backend/.env 文件）
echo 2. 运行数据库迁移: %PYTHON_CMD% manage.py migrate
echo 3. 创建超级用户: %PYTHON_CMD% manage.py createsuperuser
echo 4. 启动服务器: %PYTHON_CMD% manage.py runserver
echo.
pause







