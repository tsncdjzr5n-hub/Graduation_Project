# 项目文件结构说明

```
Graduation_Project_Duplicate/
│
├── config/                          # 配置文件目录
│   └── neo4j_config.py             # Neo4j 数据库配置
│
├── data/                            # 数据目录
│   ├── sample_components.json      # 示例组件数据
│   └── semantic_mapping.csv        # 语义映射数据
│
├── data_cleaning/                   # 数据清洗脚本
│   └── data_clearn_test.py         # 数据清洗测试脚本
│
├── docs/                            # 文档目录
│   ├── API_DOCUMENTATION.md        # API 文档
│   └── SETUP_GUIDE.md              # 设置指南
│
├── las-cloud/                       # 点云数据目录
│   ├── components_summary.json     # 组件摘要
│   ├── gate.laz                    # 点云文件
│   ├── lod200_components.json      # LOD200 组件数据
│   └── telegraph_pole.laz          # 点云文件
│
├── scripts/                         # 脚本目录
│   ├── import_excel_to_neo4j.py    # Excel 导入 Neo4j 脚本
│   ├── text_environment.py         # 环境检查脚本
│   └── archive/                    # 归档目录
│       └── old_http_server.py      # 旧的 HTTP 服务器（已弃用）
│
├── src/                             # 源代码目录
│   ├── backend/                    # 后端代码
│   │   ├── __init__.py
│   │   └── main.py                 # FastAPI 主应用
│   │
│   ├── database/                   # 数据库相关代码
│   │   ├── __init__.py
│   │   ├── neo4j_connection.py     # Neo4j 连接管理
│   │   └── data_importer.py        # 数据导入模块
│   │
│   ├── etl/                        # ETL 处理
│   │   ├── __init__.py
│   │   └── data_processor.py       # 数据处理
│   │
│   ├── models/                     # 数据模型
│   │   ├── __init__.py
│   │   └── component_models.py     # 组件模型
│   │
│   └── nlp/                        # NLP 相关
│       ├── __init__.py
│       └── chatglm_integration.py  # ChatGLM 集成
│
├── tests/                           # 测试目录
│   ├── __init__.py
│   ├── test_etl.py                 # ETL 测试
│   └── test_models.py              # 模型测试
│
├── 项目配置文件/                     # 项目配置文件
│   ├── Dockerfile                  # Docker 镜像配置
│   ├── pyproject.toml              # Python 项目配置
│   └── requirements-dev.txt        # 开发依赖
│
├── 111.html                         # 前端页面（知识图谱可视化）
├── 222.js                          # 旧的 JavaScript 文件（已集成到 HTML）
├── docker-compose.yml              # Docker Compose 配置
├── .env.example                    # 环境变量模板
├── PROJECT_STRUCTURE.md            # 本文件
├── README.md                       # 项目说明
└── requirements.txt                # Python 依赖
```

## 主要模块说明

### 前端
- **111.html**: 知识图谱可视化前端页面，使用 Cytoscape.js 和 ECharts

### 后端
- **src/backend/main.py**: FastAPI 后端服务，提供 Neo4j 数据查询 API

### 数据库
- **src/database/neo4j_connection.py**: Neo4j 数据库连接管理
- **src/database/data_importer.py**: Excel 数据导入 Neo4j 模块

### 工具脚本
- **scripts/import_excel_to_neo4j.py**: 命令行工具，用于将 Excel 文件导入 Neo4j
- **scripts/text_environment.py**: 环境配置检查脚本

## 使用流程

1. **配置环境变量**: 复制 `.env.example` 为 `.env` 并修改 Neo4j 配置
2. **导入数据**: 使用 `scripts/import_excel_to_neo4j.py` 导入 Excel 数据
3. **启动后端**: 运行 `uvicorn src.backend.main:app --reload`
4. **访问前端**: 打开浏览器访问 `http://localhost:8000`

