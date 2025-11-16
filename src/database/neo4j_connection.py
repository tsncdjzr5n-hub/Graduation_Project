"""
Neo4j 数据库连接和操作模块
"""
from neo4j import GraphDatabase
from typing import Optional, List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class Neo4jConnection:
    """Neo4j 数据库连接类"""
    
    def __init__(self, uri: str = "bolt://localhost:7687", 
                 user: str = "neo4j", 
                 password: str = "123456"):
        """
        初始化 Neo4j 连接
        
        Args:
            uri: Neo4j 数据库 URI
            user: 用户名
            password: 密码
        """
        self.uri = uri
        self.user = user
        self.password = password
        self.driver: Optional[Any] = None
        
    def connect(self) -> bool:
        """建立数据库连接"""
        try:
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            # 验证连接
            self.driver.verify_connectivity()
            logger.info(f"成功连接到 Neo4j: {self.uri}")
            return True
        except Exception as e:
            logger.error(f"连接 Neo4j 失败: {e}")
            return False
    
    def close(self):
        """关闭数据库连接"""
        if self.driver:
            self.driver.close()
            logger.info("Neo4j 连接已关闭")
    
    def execute_query(self, query: str, parameters: Optional[Dict] = None) -> List[Dict]:
        """
        执行 Cypher 查询
        
        Args:
            query: Cypher 查询语句
            parameters: 查询参数
            
        Returns:
            查询结果列表
        """
        if not self.driver:
            raise Exception("数据库未连接，请先调用 connect() 方法")
        
        try:
            with self.driver.session() as session:
                result = session.run(query, parameters or {})
                return [record.data() for record in result]
        except Exception as e:
            logger.error(f"查询执行失败: {e}")
            raise
    
    def get_all_nodes(self, label: Optional[str] = None, limit: int = 100) -> List[Dict]:
        """
        获取所有节点
        
        Args:
            label: 节点标签（可选）
            limit: 返回数量限制
            
        Returns:
            节点列表
        """
        if label:
            query = f"MATCH (n:{label}) RETURN n LIMIT $limit"
        else:
            query = "MATCH (n) RETURN n LIMIT $limit"
        
        return self.execute_query(query, {"limit": limit})
    
    def get_all_relationships(self, limit: int = 100) -> List[Dict]:
        """
        获取所有关系
        
        Args:
            limit: 返回数量限制
            
        Returns:
            关系列表
        """
        query = """
        MATCH (a)-[r]->(b)
        RETURN a, r, b
        LIMIT $limit
        """
        return self.execute_query(query, {"limit": limit})
    
    def get_graph_data(self, limit: int = 100) -> Dict:
        """
        获取图谱数据（节点和关系），用于前端可视化
        
        Args:
            limit: 返回数量限制
            
        Returns:
            包含节点和边的字典
        """
        # 获取节点
        nodes_query = f"""
        MATCH (n)
        RETURN id(n) as id, labels(n) as labels, properties(n) as properties
        LIMIT $limit
        """
        nodes_result = self.execute_query(nodes_query, {"limit": limit})
        
        # 获取关系
        edges_query = f"""
        MATCH (a)-[r]->(b)
        RETURN id(a) as source, id(b) as target, type(r) as type, properties(r) as properties
        LIMIT $limit
        """
        edges_result = self.execute_query(edges_query, {"limit": limit})
        
        # 格式化数据
        nodes = []
        node_ids = set()
        
        for node in nodes_result:
            node_id = str(node['id'])
            if node_id not in node_ids:
                node_ids.add(node_id)
                labels = node.get('labels', [])
                label = labels[0] if labels else 'Node'
                properties = node.get('properties') or {}
                
                # 为节点生成显示标签 - 尝试多种可能的字段
                display_label = (
                    properties.get('name') or 
                    properties.get('名称') or
                    properties.get('title') or 
                    properties.get('标题') or
                    properties.get('id') or 
                    str(properties.get('节点名称', '')) or
                    str(properties.get('节点ID', '')) or
                    label
                )
                
                # 如果还是没有，使用节点ID
                if not display_label or display_label == 'Node':
                    display_label = node_id
                
                nodes.append({
                    'id': node_id,
                    'label': label,
                    'displayLabel': str(display_label),
                    'properties': properties
                })
        
        edges = []
        for edge in edges_result:
            source_id = str(edge['source'])
            target_id = str(edge['target'])
            
            # 确保源节点和目标节点都在节点列表中
            if source_id in node_ids and target_id in node_ids:
                edges.append({
                    'source': source_id,
                    'target': target_id,
                    'type': edge['type'],
                    'label': edge['type'],
                    'properties': edge['properties'] or {}
                })
        
        return {
            'nodes': nodes,
            'edges': edges
        }
    
    def clear_database(self):
        """清空数据库（谨慎使用）"""
        query = "MATCH (n) DETACH DELETE n"
        self.execute_query(query)
        logger.warning("数据库已清空")
    
    def __enter__(self):
        """上下文管理器入口"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.close()


# 全局连接实例
_connection: Optional[Neo4jConnection] = None


def get_connection() -> Neo4jConnection:
    """获取全局数据库连接实例，尝试多个密码"""
    global _connection
    if _connection is None:
        # 从环境变量或配置文件读取连接信息
        import os
        uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        user = os.getenv("NEO4J_USER", "neo4j")
        
        # 尝试从环境变量获取密码
        password = os.getenv("NEO4J_PASSWORD")
        
        # 如果环境变量没有密码，尝试多个可能的密码
        if not password:
            password_options = [
                "123456",
                "123789789zjj",
                "123789789Zjj",
                "123789789Zjj."
            ]
            
            # 尝试每个密码
            password = None
            for pwd in password_options:
                test_conn = Neo4jConnection(uri, user, pwd)
                if test_conn.connect():
                    password = pwd
                    test_conn.close()
                    logger.info(f"成功使用密码连接到 Neo4j")
                    break
                test_conn.close()
            
            if not password:
                # 如果所有密码都失败，使用第一个密码作为默认值，但会记录警告
                password = password_options[0]
                logger.warning("无法使用任何密码连接，将使用第一个密码尝试连接")
        
        _connection = Neo4jConnection(uri, user, password)
        if not _connection.connect():
            logger.error("Neo4j 连接失败，某些功能可能无法使用")
    return _connection

