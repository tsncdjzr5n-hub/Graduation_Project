@echo off
chcp 65001 >nul
echo 正在安装核心依赖...
echo.

echo 使用国内镜像源安装（如果网络较慢）...
pip install neo4j pandas openpyxl fastapi uvicorn -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo 安装完成！
echo.
pause

