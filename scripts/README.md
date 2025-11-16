# 脚本说明

## import_excel_to_neo4j.py

将 Excel 文件导入 Neo4j 数据库的脚本。

### 使用方法

```bash
python scripts/import_excel_to_neo4j.py --file path/to/your/file.xlsx
```

### 参数说明

- `--file, -f`: Excel 文件路径（必需）
- `--uri`: Neo4j 数据库 URI（默认: bolt://localhost:7687）
- `--user, -u`: Neo4j 用户名（默认: neo4j）
- `--password, -p`: Neo4j 密码（默认: 123456）
- `--label, -l`: 节点标签（默认: Entity）
- `--rel-label, -r`: 关系标签（可选）
- `--id-column, -i`: ID 列名（可选，将自动检测）
- `--clear`: 导入前清空数据库（谨慎使用）

### 示例

```bash
# 基本导入
python scripts/import_excel_to_neo4j.py -f D:/Graduation_project/Graduation_Project/test.xlsx

# 指定节点标签和关系标签
python scripts/import_excel_to_neo4j.py -f test.xlsx -l Entity -r RELATED_TO

# 指定 Neo4j 连接信息
python scripts/import_excel_to_neo4j.py -f test.xlsx --uri bolt://localhost:7687 -u neo4j -p 123456
```

## text_environment.py

检查项目环境配置的脚本。

### 使用方法

```bash
python scripts/text_environment.py
```

将检查：
- Python 版本
- 虚拟环境
- 必需的 Python 包

