@echo off
chcp 65001 >nul
echo 正在启动知识图谱可视化系统后端服务...
echo.
echo 请确保 Neo4j 数据库已启动！
echo.
python -m uvicorn src.backend.main:app --reload --host 0.0.0.0 --port 8000
pause

