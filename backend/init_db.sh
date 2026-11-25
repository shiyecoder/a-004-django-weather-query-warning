#!/bin/bash

echo "========================================"
echo "数据库初始化脚本"
echo "========================================"
echo ""

# 检查Python是否安装
if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
elif command -v python &> /dev/null; then
    PYTHON_CMD=python
else
    echo "[错误] 未检测到Python，请先安装Python"
    exit 1
fi

echo "使用命令: $PYTHON_CMD"
echo ""

# 执行初始化脚本
$PYTHON_CMD init_db.py

if [ $? -ne 0 ]; then
    echo ""
    echo "[错误] 数据库初始化失败"
    exit 1
fi

echo ""







