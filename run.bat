@echo off
echo 启动学生管理系统...
echo.

REM 检查Python是否安装
python --version > nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.6或更高版本
    pause
    exit /b 1
)

echo 正在启动学生管理系统...

REM 运行主程序
python student_management_system.py

REM 检查程序退出代码
if %errorlevel% neq 0 (
    echo.
    echo 程序运行出错，退出代码: %errorlevel%
    pause
) else (
    echo.
    echo 程序正常退出
)

pause