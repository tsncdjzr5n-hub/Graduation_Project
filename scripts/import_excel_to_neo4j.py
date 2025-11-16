#!/usr/bin/env python3
"""
Excel 数据导入 Neo4j 脚本
使用方法：
    python scripts/import_excel_to_neo4j.py --file path/to/file.xlsx
"""
import sys
import os
import argparse
import logging
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
project_root_str = str(project_root.resolve())
sys.path.insert(0, project_root_str)

# 确保当前工作目录在项目根目录（这样导入更可靠）
os.chdir(project_root_str)

# 调试信息（可选）
if os.getenv('DEBUG'):
    print(f"项目根目录: {project_root_str}")
    print(f"Python 路径: {sys.path[:3]}")
    print(f"当前工作目录: {os.getcwd()}")

from src.database.neo4j_connection import Neo4jConnection
from src.database.data_importer import ExcelToNeo4jImporter

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description='将 Excel 文件导入 Neo4j')
    parser.add_argument('--file', '-f', type=str, required=True,
                       help='Excel 文件路径')
    parser.add_argument('--uri', type=str, default='bolt://localhost:7687',
                       help='Neo4j 数据库 URI (默认: bolt://localhost:7687)')
    parser.add_argument('--user', '-u', type=str, default='neo4j',
                       help='Neo4j 用户名 (默认: neo4j)')
    parser.add_argument('--password', '-p', type=str, default='123456',
                       help='Neo4j 密码 (默认: 123456)')
    parser.add_argument('--label', '-l', type=str, default='Entity',
                       help='节点标签 (默认: Entity)')
    parser.add_argument('--rel-label', '-r', type=str, default=None,
                       help='关系标签 (可选)')
    parser.add_argument('--id-column', '-i', type=str, default=None,
                       help='ID 列名 (可选，将自动检测)')
    parser.add_argument('--clear', action='store_true',
                       help='导入前清空数据库（谨慎使用）')
    
    args = parser.parse_args()
    
    # 检查文件是否存在
    file_path = Path(args.file)
    if not file_path.exists():
        logger.error(f"文件不存在: {file_path}")
        return 1
    
    # 连接 Neo4j
    logger.info(f"正在连接到 Neo4j: {args.uri}")
    connection = Neo4jConnection(args.uri, args.user, args.password)
    
    try:
        logger.info(f"尝试连接 Neo4j: {args.uri}, 用户: {args.user}")
        if not connection.connect():
            logger.error("连接 Neo4j 失败，请检查配置和密码")
            # 如果指定密码失败，尝试其他密码
            if args.password:
                logger.info("尝试其他可能的密码...")
                password_options = ["123456", "123789789zjj", "123789789Zjj", "123789789Zjj."]
                for pwd in password_options:
                    if pwd != args.password:
                        test_conn = Neo4jConnection(args.uri, args.user, pwd)
                        if test_conn.connect():
                            logger.info(f"成功使用密码连接到 Neo4j")
                            connection = test_conn
                            break
                        test_conn.close()
                else:
                    return 1
            else:
                return 1
        
        # 清空数据库（如果指定）
        if args.clear:
            logger.warning("正在清空数据库...")
            connection.clear_database()
        
        # 导入数据
        logger.info(f"开始导入文件: {file_path}")
        importer = ExcelToNeo4jImporter(connection)
        
        if args.id_column:
            stats = importer.import_excel(
                str(file_path),
                node_label=args.label,
                relationship_label=args.rel_label,
                id_column=args.id_column
            )
        else:
            stats = importer.import_with_auto_detection(str(file_path))
        
        # 输出统计信息
        logger.info("=" * 50)
        logger.info("导入完成！")
        logger.info(f"创建的节点数: {stats['nodes_created']}")
        logger.info(f"创建的关系数: {stats['relationships_created']}")
        if stats['errors']:
            logger.warning(f"错误数: {len(stats['errors'])}")
            for error in stats['errors']:
                logger.warning(f"  - {error}")
        logger.info("=" * 50)
        
        return 0
        
    except Exception as e:
        logger.error(f"导入失败: {e}", exc_info=True)
        return 1
    finally:
        connection.close()


if __name__ == "__main__":
    sys.exit(main())

