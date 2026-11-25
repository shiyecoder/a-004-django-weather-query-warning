#!/bin/bash

echo "========================================"
echo "天气系统 - 后端依赖安装脚本"
echo "========================================"
echo ""

# 检查Python是否安装
if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
    echo "[成功] 检测到Python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD=python
    echo "[成功] 检测到Python"
else
    echo "[错误] 未检测到Python，请先安装Python"
    echo "Ubuntu/Debian: sudo apt-get install python3 python3-pip"
    echo "Mac: brew install python3"
    exit 1
fi

echo ""
echo "当前Python版本:"
$PYTHON_CMD --version
echo ""

# 检查pip是否可用
if ! $PYTHON_CMD -m pip --version &> /dev/null; then
    echo "[错误] pip不可用，尝试安装pip..."
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo apt-get install python3-pip
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        brew install python3
    fi
fi

echo ""
echo "========================================"
echo "开始安装依赖包..."
echo "========================================"
echo ""

# 升级pip
echo "[1/3] 升级pip..."
$PYTHON_CMD -m pip install --upgrade pip

echo ""
echo "[2/3] 安装项目依赖..."
$PYTHON_CMD -m pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo ""
    echo "[警告] 部分依赖安装失败"
    echo "如果mysqlclient安装失败，请参考INSTALL.md中的说明"
    echo ""
else
    echo ""
    echo "[成功] 所有依赖安装完成！"
    echo ""
fi

echo "[3/3] 检查安装结果..."
$PYTHON_CMD -m pip list | grep Django

echo ""
echo "========================================"
echo "安装完成！"
echo "========================================"
echo ""
echo "下一步："
echo "1. 配置数据库连接（编辑 backend/.env 文件）"
echo "2. 运行数据库迁移: $PYTHON_CMD manage.py migrate"
echo "3. 创建超级用户: $PYTHON_CMD manage.py createsuperuser"
echo "4. 启动服务器: $PYTHON_CMD manage.py runserver"
echo ""







