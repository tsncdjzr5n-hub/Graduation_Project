"""
Neo4j 配置模块
"""
import os
from typing import Dict

# Neo4j 连接配置
NEO4J_CONFIG: Dict[str, str] = {
    "uri": os.getenv("NEO4J_URI", "bolt://localhost:7687"),
    "user": os.getenv("NEO4J_USER", "neo4j"),
    "password": os.getenv("NEO4J_PASSWORD", "123456"),
    # 尝试多个密码
    "password_options": [
        "123456",
        "123789789zjj",
        "123789789Zjj",
        "123789789Zjj."
    ]
}


def get_neo4j_config() -> Dict[str, str]:
    """获取 Neo4j 配置，尝试多个密码"""
    config = NEO4J_CONFIG.copy()
    
    # 如果设置了环境变量密码，优先使用
    env_password = os.getenv("NEO4J_PASSWORD")
    if env_password:
        return {
            "uri": config["uri"],
            "user": config["user"],
            "password": env_password
        }
    
    # 否则尝试配置中的密码列表
    return {
        "uri": config["uri"],
        "user": config["user"],
        "password_options": config["password_options"]
    }

