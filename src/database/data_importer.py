"""
数据导入模块：将 Excel 文件导入 Neo4j
"""
import pandas as pd
from typing import Dict, List, Optional
import logging
from .neo4j_connection import Neo4jConnection

logger = logging.getLogger(__name__)


class ExcelToNeo4jImporter:
    """Excel 数据导入 Neo4j 的类"""
    
    def __init__(self, connection: Neo4jConnection):
        """
        初始化导入器
        
        Args:
            connection: Neo4j 连接对象
        """
        self.connection = connection
    
    def import_excel_multisheet(self, file_path: str) -> Dict:
        """
        导入多sheet Excel文件到 Neo4j
        Sheet1: 节点数据
        Sheet2: 关系边数据
        Sheet3: 集合节点数据
        
        Args:
            file_path: Excel 文件路径
            
        Returns:
            导入统计信息
        """
        try:
            stats = {
                'nodes_created': 0,
                'relationships_created': 0,
                'errors': []
            }
            
            # 读取所有sheet
            excel_file = pd.ExcelFile(file_path)
            logger.info(f"检测到的Sheet: {excel_file.sheet_names}")
            
            # Sheet1: 节点数据
            if len(excel_file.sheet_names) >= 1:
                sheet1_name = excel_file.sheet_names[0]
                logger.info(f"正在导入Sheet1 ({sheet1_name}): 节点数据")
                df_nodes = pd.read_excel(file_path, sheet_name=sheet1_name)
                logger.info(f"节点数据: {len(df_nodes)} 行, 列: {df_nodes.columns.tolist()}")
                
                # 查找ID列
                id_column = None
                possible_id_columns = ['Global_id','id', 'ID', 'Id', '节点', 'Name','name', '名称', 'title', '标题', '节点名称', '节点ID']
                for col in possible_id_columns:
                    if col in df_nodes.columns:
                        id_column = col
                        break
                
                if not id_column and len(df_nodes.columns) > 0:
                    id_column = df_nodes.columns[0]
                
                # 创建节点
                for idx, row in df_nodes.iterrows():
                    try:
                        node_id = str(row[id_column]) if id_column and pd.notna(row[id_column]) else f"node_{idx}"
                        properties = {col: str(val) for col, val in row.items() if pd.notna(val) and col != id_column}
                        
                        # 创建节点，标签为Entity
                        query = """
                        MERGE (n:Entity {id: $id})
                        SET n += $properties
                        RETURN n
                        """
                        self.connection.execute_query(query, {
                            'id': node_id,
                            'properties': properties
                        })
                        stats['nodes_created'] += 1
                        
                    except Exception as e:
                        error_msg = f"创建节点失败 (行 {idx}): {e}"
                        logger.error(error_msg)
                        stats['errors'].append(error_msg)
            
            # Sheet2: 关系边数据
            if len(excel_file.sheet_names) >= 2:
                sheet2_name = excel_file.sheet_names[1]
                logger.info(f"正在导入Sheet2 ({sheet2_name}): 关系边数据")
                df_edges = pd.read_excel(file_path, sheet_name=sheet2_name)
                logger.info(f"关系数据: {len(df_edges)} 行, 列: {df_edges.columns.tolist()}")
                
                # 查找源节点和目标节点列
                source_col = None
                target_col = None
                rel_type_col = None
                
                possible_source = ['source', 'from', '源', '起始', 'parent', '父节点', '起始节点', '源节点']
                possible_target = ['target', 'to', '目标', '终止', 'child', '子节点', '目标节点', '终止节点']
                possible_rel = ['type', 'relationship', '关系', '类型', '关系类型', 'rel_type']
                
                for col in df_edges.columns:
                    col_lower = str(col).lower()
                    if any(kw in col_lower for kw in possible_source):
                        source_col = col
                    elif any(kw in col_lower for kw in possible_target):
                        target_col = col
                    elif any(kw in col_lower for kw in possible_rel):
                        rel_type_col = col
                
                # 如果没找到，尝试第一列和第二列
                if not source_col and len(df_edges.columns) >= 2:
                    source_col = df_edges.columns[0]
                    target_col = df_edges.columns[1]
                    if len(df_edges.columns) >= 3:
                        rel_type_col = df_edges.columns[2]
                
                # 创建关系
                for idx, row in df_edges.iterrows():
                    try:
                        source_id = str(row[source_col]) if source_col and pd.notna(row[source_col]) else None
                        target_id = str(row[target_col]) if target_col and pd.notna(row[target_col]) else None
                        rel_type = str(row[rel_type_col]) if rel_type_col and pd.notna(row[rel_type_col]) else "RELATED_TO"
                        
                        if source_id and target_id:
                            # 获取关系的其他属性
                            rel_properties = {col: str(val) for col, val in row.items() 
                                            if pd.notna(val) and col not in [source_col, target_col, rel_type_col]}
                            
                            query = f"""
                            MATCH (a:Entity {{id: $source_id}})
                            MATCH (b:Entity {{id: $target_id}})
                            MERGE (a)-[r:{rel_type}]->(b)
                            SET r += $properties
                            RETURN r
                            """
                            self.connection.execute_query(query, {
                                'source_id': source_id,
                                'target_id': target_id,
                                'properties': rel_properties
                            })
                            stats['relationships_created'] += 1
                            
                    except Exception as e:
                        error_msg = f"创建关系失败 (行 {idx}): {e}"
                        logger.error(error_msg)
                        stats['errors'].append(error_msg)
            
            # Sheet3: 集合节点数据
            if len(excel_file.sheet_names) >= 3:
                sheet3_name = excel_file.sheet_names[2]
                logger.info(f"正在导入Sheet3 ({sheet3_name}): 集合节点数据")
                df_collections = pd.read_excel(file_path, sheet_name=sheet3_name)
                logger.info(f"集合节点数据: {len(df_collections)} 行, 列: {df_collections.columns.tolist()}")
                
                # 查找集合名称和包含的节点
                collection_col = None
                member_col = None
                
                possible_collection = ['collection', 'set', '集合', '组', '集合名称', 'collection_name']
                possible_member = ['member', 'node', '成员', '节点', '包含节点', 'member_node']
                
                for col in df_collections.columns:
                    col_lower = str(col).lower()
                    if any(kw in col_lower for kw in possible_collection):
                        collection_col = col
                    elif any(kw in col_lower for kw in possible_member):
                        member_col = col
                
                if not collection_col and len(df_collections.columns) >= 1:
                    collection_col = df_collections.columns[0]
                if not member_col and len(df_collections.columns) >= 2:
                    member_col = df_collections.columns[1]
                
                # 创建集合节点和关系
                for idx, row in df_collections.iterrows():
                    try:
                        collection_name = str(row[collection_col]) if collection_col and pd.notna(row[collection_col]) else f"Collection_{idx}"
                        member_id = str(row[member_col]) if member_col and pd.notna(row[member_col]) else None
                        
                        if member_id:
                            # 创建集合节点（如果不存在）
                            query1 = """
                            MERGE (c:Collection {name: $name})
                            ON CREATE SET c.created = timestamp()
                            RETURN c
                            """
                            self.connection.execute_query(query1, {'name': collection_name})
                            
                            # 创建集合包含关系
                            query2 = """
                            MATCH (c:Collection {name: $collection_name})
                            MATCH (n:Entity {id: $member_id})
                            MERGE (c)-[:CONTAINS]->(n)
                            RETURN c, n
                            """
                            self.connection.execute_query(query2, {
                                'collection_name': collection_name,
                                'member_id': member_id
                            })
                            stats['relationships_created'] += 1
                            
                    except Exception as e:
                        error_msg = f"创建集合节点失败 (行 {idx}): {e}"
                        logger.error(error_msg)
                        stats['errors'].append(error_msg)
            
            logger.info(f"导入完成: {stats}")
            return stats
            
        except Exception as e:
            error_msg = f"导入多sheet Excel文件失败: {e}"
            logger.error(error_msg)
            raise Exception(error_msg)
    
    def import_excel(self, file_path: str, 
                    node_label: str = "Entity",
                    relationship_label: Optional[str] = None,
                    id_column: Optional[str] = None) -> Dict:
        """
        导入 Excel 文件到 Neo4j
        
        Args:
            file_path: Excel 文件路径
            node_label: 节点标签
            relationship_label: 关系标签（如果为 None，则只创建节点）
            id_column: 用作节点 ID 的列名（如果为 None，则使用行号）
            
        Returns:
            导入统计信息
        """
        try:
            # 读取 Excel 文件
            df = pd.read_excel(file_path)
            logger.info(f"成功读取 Excel 文件: {file_path}, 共 {len(df)} 行")
            logger.info(f"列名: {df.columns.tolist()}")
            
            # 清空数据库（可选，根据需求决定）
            # self.connection.clear_database()
            
            stats = {
                'nodes_created': 0,
                'relationships_created': 0,
                'errors': []
            }
            
            # 确定 ID 列
            if id_column is None:
                # 尝试找到可能的 ID 列
                possible_id_columns = ['id', 'ID', 'Id', '节点', 'name', '名称', 'title', '标题']
                id_column = None
                for col in possible_id_columns:
                    if col in df.columns:
                        id_column = col
                        break
            
            # 创建节点
            nodes_data = []
            for idx, row in df.iterrows():
                try:
                    node_id = str(row[id_column]) if id_column and id_column in row else f"node_{idx}"
                    properties = {col: str(val) for col, val in row.items() if pd.notna(val)}
                    
                    # 创建节点
                    query = f"""
                    MERGE (n:{node_label} {{id: $id}})
                    SET n += $properties
                    RETURN n
                    """
                    self.connection.execute_query(query, {
                        'id': node_id,
                        'properties': properties
                    })
                    stats['nodes_created'] += 1
                    nodes_data.append({'id': node_id, 'properties': properties})
                    
                except Exception as e:
                    error_msg = f"创建节点失败 (行 {idx}): {e}"
                    logger.error(error_msg)
                    stats['errors'].append(error_msg)
            
            # 如果指定了关系标签，尝试创建关系
            if relationship_label and len(nodes_data) > 1:
                # 这里可以根据实际数据情况创建关系
                # 例如：如果有源节点列和目标节点列
                source_col = None
                target_col = None
                
                possible_source = ['source', 'from', '源', '起始', 'parent', '父节点']
                possible_target = ['target', 'to', '目标', '终止', 'child', '子节点']
                
                for col in possible_source:
                    if col in df.columns:
                        source_col = col
                        break
                
                for col in possible_target:
                    if col in df.columns:
                        target_col = col
                        break
                
                if source_col and target_col:
                    for idx, row in df.iterrows():
                        try:
                            source_id = str(row[source_col]) if pd.notna(row[source_col]) else None
                            target_id = str(row[target_col]) if pd.notna(row[target_col]) else None
                            
                            if source_id and target_id:
                                query = f"""
                                MATCH (a:{node_label} {{id: $source_id}})
                                MATCH (b:{node_label} {{id: $target_id}})
                                MERGE (a)-[r:{relationship_label}]->(b)
                                RETURN r
                                """
                                self.connection.execute_query(query, {
                                    'source_id': source_id,
                                    'target_id': target_id
                                })
                                stats['relationships_created'] += 1
                        except Exception as e:
                            error_msg = f"创建关系失败 (行 {idx}): {e}"
                            logger.error(error_msg)
                            stats['errors'].append(error_msg)
            
            logger.info(f"导入完成: {stats}")
            return stats
            
        except Exception as e:
            error_msg = f"导入 Excel 文件失败: {e}"
            logger.error(error_msg)
            raise Exception(error_msg)
    
    def import_with_auto_detection(self, file_path: str) -> Dict:
        """
        自动检测 Excel 结构并导入
        
        该方法会尝试自动识别：
        - 多sheet文件（3个sheet：节点、关系、集合）
        - 单sheet文件的节点和关系
        - ID 列
        - 关系列
        """
        try:
            excel_file = pd.ExcelFile(file_path)
            sheet_names = excel_file.sheet_names
            logger.info(f"开始自动检测导入: {file_path}")
            logger.info(f"检测到的Sheet: {sheet_names}")
            
            # 如果有多于1个sheet，使用多sheet导入
            if len(sheet_names) >= 2:
                logger.info("检测到多sheet文件，使用多sheet导入模式")
                return self.import_excel_multisheet(file_path)
            
            # 单sheet文件，使用原有逻辑
            df = pd.read_excel(file_path)
            columns = df.columns.tolist()
            logger.info(f"单sheet文件，检测到的列: {columns}")
            
            if len(columns) == 1:
                # 单列：创建节点
                node_label = "Entity"
                stats = self.import_excel(file_path, node_label=node_label, 
                                         id_column=columns[0])
            elif len(columns) == 2:
                # 两列：可能是源节点和目标节点
                node_label = "Entity"
                relationship_label = "RELATED_TO"
                # 先创建节点
                for col in columns:
                    stats = self.import_excel(file_path, node_label=node_label,
                                             id_column=col)
                # 然后创建关系（需要重新读取并处理）
                stats = self.import_excel(file_path, node_label=node_label,
                                         relationship_label=relationship_label,
                                         id_column=columns[0])
            else:
                # 多列：尝试智能导入
                stats = self.import_excel(file_path, node_label="Entity")
            
            return stats
            
        except Exception as e:
            logger.error(f"自动检测导入失败: {e}")
            raise

