# 知识图谱可视化系统

基于 Neo4j 的知识图谱可视化与问答系统，支持从 Excel 文件导入数据并在网页上可视化展示。

## 功能特性

- 📊 **知识图谱可视化**: 使用 Cytoscape.js 展示 Neo4j 图谱数据
- 📈 **数据统计分析**: 使用 ECharts 展示图谱统计信息
- 💬 **智能问答**: 集成问答功能，支持图谱相关查询
- 📥 **Excel 数据导入**: 支持将 Excel 文件导入 Neo4j
- 🔄 **实时数据刷新**: 支持从 Neo4j 实时加载和刷新数据

## 项目结构

详见 [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md)

## 快速开始

### 1. 环境准备

确保已安装：
- Python 3.8+
- Neo4j Desktop 或 Neo4j Community Edition
- 建议使用虚拟环境

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置 Neo4j

1. 启动 Neo4j Desktop，创建一个新的实例（建议命名为"拓扑数据测试"）
2. 启动该实例
3. 复制 `.env.example` 为 `.env`，修改 Neo4j 连接配置：

```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=你的密码
```

### 4. 导入数据

使用脚本将 Excel 文件导入 Neo4j：

```bash
python scripts/import_excel_to_neo4j.py -f D:/Graduation_project/Graduation_Project/test.xlsx
```

详细说明请参考 [scripts/README.md](scripts/README.md)

### 5. 启动后端服务

```bash
uvicorn src.backend.main:app --reload
```

或者：

```bash
python -m uvicorn src.backend.main:app --reload
```

### 6. 访问前端

打开浏览器访问：`http://localhost:8000`

## API 接口

### 获取图谱数据

```
GET /api/graph?limit=100
```

### 获取节点列表

```
GET /api/nodes?label=Entity&limit=100
```

### 获取关系列表

```
GET /api/relationships?limit=100
```

### 获取统计信息

```
GET /api/stats
```

### 执行自定义查询

```
POST /api/query
Content-Type: application/json

{
  "query": "MATCH (n) RETURN n LIMIT 10",
  "parameters": {}
}
```

详细 API 文档请参考 [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md)

## 技术栈

### 后端
- **FastAPI**: 现代、快速的 Web 框架
- **Neo4j**: 图数据库
- **pandas**: 数据处理
- **openpyxl**: Excel 文件读取

### 前端
- **Cytoscape.js**: 图可视化
- **ECharts**: 数据图表
- **原生 JavaScript**: 交互逻辑

## 开发说明

### 环境检查

运行环境检查脚本：

```bash
python scripts/text_environment.py
```

### 项目配置

项目配置文件位于 `项目配置文件/` 目录：
- `pyproject.toml`: Python 项目配置
- `Dockerfile`: Docker 镜像配置
- `requirements-dev.txt`: 开发依赖

## 常见问题

### Neo4j 连接失败

1. 确保 Neo4j 实例已启动
2. 检查连接 URI、用户名和密码是否正确
3. 检查防火墙设置

### 数据导入失败

1. 确保 Excel 文件格式正确
2. 检查 Neo4j 连接是否正常
3. 查看脚本输出的错误信息

### 前端无法加载数据

1. 确保后端服务正在运行
2. 打开浏览器开发者工具查看网络请求
3. 检查 CORS 配置

## 许可证

本项目为毕业设计项目。

## 作者

张俊杰

