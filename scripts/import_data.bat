@echo off
chcp 65001 >nul
echo 正在导入 Excel 数据到 Neo4j...
echo.
set /p file_path="请输入 Excel 文件路径（或直接回车使用默认路径）: "
if "%file_path%"=="" set file_path=D:\Graduation_project\Graduation_Project\test.xlsx

set /p password="请输入 Neo4j 密码（直接回车将尝试多个密码）: "

if "%password%"=="" (
    echo 将尝试多个密码...
    python scripts\import_excel_to_neo4j.py --file "%file_path%" --user neo4j
) else (
    python scripts\import_excel_to_neo4j.py --file "%file_path%" --user neo4j --password "%password%"
)

pause

