#!/bin/bash
echo "启动学生管理系统..."
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "错误: 未找到Python，请先安装Python 3.6或更高版本"
        if [[ "$OSTYPE" == "darwin"* ]]; then
            echo "macOS用户可以使用: brew install python3"
        elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
            echo "Linux用户可以使用: sudo apt-get install python3 或 sudo yum install python3"
        fi
        read -p "按任意键继续..."
        exit 1
    fi
fi

# 检查Python版本
PYTHON_CMD="python3"
if ! command -v python3 &> /dev/null; then
    PYTHON_CMD="python"
fi

echo "正在使用 $PYTHON_CMD 启动学生管理系统..."
echo ""

# 运行主程序
$PYTHON_CMD student_management_system.py

# 检查程序退出代码
if [ $? -ne 0 ]; then
    echo ""
    echo "程序运行出错，退出代码: $?"
    read -p "按任意键继续..."
else
    echo ""
    echo "程序正常退出"
    read -p "按任意键继续..."
fi