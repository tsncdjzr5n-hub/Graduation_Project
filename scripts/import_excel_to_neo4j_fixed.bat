@echo off
chcp 65001 >nul
echo 正在导入 Excel 数据到 Neo4j...
echo.

REM 切换到项目根目录
cd /d "%~dp0\.."

REM 检查虚拟环境
if not exist ".venv\Scripts\python.exe" (
    echo 错误: 未找到虚拟环境！
    echo 请先激活虚拟环境：.venv\Scripts\activate
    pause
    exit /b 1
)

REM 设置默认文件路径
set DEFAULT_FILE=D:\Graduation_project\Graduation_Project\test.xlsx

set /p file_path="请输入 Excel 文件路径（直接回车使用默认: %DEFAULT_FILE%）: "
if "%file_path%"=="" set file_path=%DEFAULT_FILE%

set /p password="请输入 Neo4j 密码（直接回车将尝试多个密码）: "

REM 从项目根目录运行脚本
if "%password%"=="" (
    echo 将尝试多个密码...
    .venv\Scripts\python.exe scripts\import_excel_to_neo4j.py --file "%file_path%" --user neo4j
) else (
    .venv\Scripts\python.exe scripts\import_excel_to_neo4j.py --file "%file_path%" --user neo4j --password "%password%"
)

pause

