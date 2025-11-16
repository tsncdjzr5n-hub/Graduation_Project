"""
FastAPI 后端主文件
提供 Neo4j 图谱数据查询 API
"""
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from typing import Optional, Dict, Any
import logging
import os
from pathlib import Path
from pydantic import BaseModel

from ..database.neo4j_connection import get_connection, Neo4jConnection
from ..auth.auth import verify_login, create_session, get_session, logout

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建 FastAPI 应用
app = FastAPI(
    title="知识图谱可视化系统 API",
    description="基于 Neo4j 的知识图谱可视化后端服务",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Neo4j 连接
neo4j_conn: Optional[Neo4jConnection] = None


@app.on_event("startup")
async def startup_event():
    """应用启动时初始化 Neo4j 连接"""
    global neo4j_conn
    try:
        neo4j_conn = get_connection()
        if not neo4j_conn.connect():
            logger.warning("Neo4j 连接失败，某些功能可能无法使用")
    except Exception as e:
        logger.error(f"Neo4j 初始化失败: {e}")
        neo4j_conn = None


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时关闭 Neo4j 连接"""
    global neo4j_conn
    if neo4j_conn:
        neo4j_conn.close()


# 请求模型
class LoginRequest(BaseModel):
    username: str
    password: str


@app.get("/")
async def root():
    """根路径，返回前端页面"""
    html_path = Path(__file__).parent.parent.parent / "index.html"
    if html_path.exists():
        return FileResponse(html_path)
    # 如果没有index.html，返回111.html
    html_path = Path(__file__).parent.parent.parent / "111.html"
    if html_path.exists():
        return FileResponse(html_path)
    return {"message": "知识图谱可视化系统 API", "status": "running"}


@app.post("/api/login")
async def login(request: LoginRequest):
    """用户登录"""
    logger.info(f"登录请求: username={request.username}")
    try:
        user = verify_login(request.username, request.password)
        if user:
            logger.info(f"登录成功: {request.username}, role={user['role']}")
            session_token = create_session(request.username)
            return {
                "success": True,
                "session_token": session_token,
                "user": {
                    "username": user["username"],
                    "role": user["role"]
                }
            }
        else:
            logger.warning(f"登录失败: 用户名或密码错误 (username={request.username})")
            # 返回JSON格式的错误响应，而不是抛出HTTPException
            from fastapi.responses import JSONResponse
            return JSONResponse(
                status_code=401,
                content={
                    "success": False,
                    "detail": "用户名或密码错误",
                    "message": "用户名或密码错误"
                }
            )
    except Exception as e:
        logger.error(f"登录过程出错: {e}", exc_info=True)
        from fastapi.responses import JSONResponse
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "detail": f"登录失败: {str(e)}",
                "message": "服务器错误，请稍后重试"
            }
        )


class LogoutRequest(BaseModel):
    session_token: str


@app.post("/api/logout")
async def logout_api(request: LogoutRequest):
    """用户登出"""
    logout(request.session_token)
    return {"success": True}


@app.get("/api/me")
async def get_current_user(x_session_token: Optional[str] = Header(None)):
    """获取当前用户信息"""
    session_token = x_session_token
    if not session_token:
        raise HTTPException(status_code=401, detail="未登录")
    
    session = get_session(session_token)
    if session:
        return {
            "success": True,
            "user": {
                "username": session["username"],
                "role": session["role"]
            }
        }
    else:
        raise HTTPException(status_code=401, detail="会话已过期")


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "neo4j_connected": neo4j_conn is not None and neo4j_conn.driver is not None
    }


@app.get("/api/graph")
async def get_graph(limit: int = 100):
    """
    获取图谱数据
    
    Args:
        limit: 返回节点和关系的数量限制
        
    Returns:
        包含节点和边的图谱数据
    """
    if not neo4j_conn:
        raise HTTPException(status_code=503, detail="Neo4j 未连接")
    
    try:
        graph_data = neo4j_conn.get_graph_data(limit=limit)
        return {
            "success": True,
            "data": graph_data,
            "nodes_count": len(graph_data.get("nodes", [])),
            "edges_count": len(graph_data.get("edges", []))
        }
    except Exception as e:
        logger.error(f"获取图谱数据失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取图谱数据失败: {str(e)}")


@app.get("/api/nodes")
async def get_nodes(label: Optional[str] = None, limit: int = 100):
    """
    获取节点列表
    
    Args:
        label: 节点标签（可选）
        limit: 返回数量限制
        
    Returns:
        节点列表
    """
    if not neo4j_conn:
        raise HTTPException(status_code=503, detail="Neo4j 未连接")
    
    try:
        nodes = neo4j_conn.get_all_nodes(label=label, limit=limit)
        return {
            "success": True,
            "data": nodes,
            "count": len(nodes)
        }
    except Exception as e:
        logger.error(f"获取节点失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取节点失败: {str(e)}")


@app.get("/api/relationships")
async def get_relationships(limit: int = 100):
    """
    获取关系列表
    
    Args:
        limit: 返回数量限制
        
    Returns:
        关系列表
    """
    if not neo4j_conn:
        raise HTTPException(status_code=503, detail="Neo4j 未连接")
    
    try:
        relationships = neo4j_conn.get_all_relationships(limit=limit)
        return {
            "success": True,
            "data": relationships,
            "count": len(relationships)
        }
    except Exception as e:
        logger.error(f"获取关系失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取关系失败: {str(e)}")


@app.post("/api/query")
async def execute_query(query: str, parameters: Optional[Dict[str, Any]] = None):
    """
    执行自定义 Cypher 查询
    
    Args:
        query: Cypher 查询语句
        parameters: 查询参数（可选）
        
    Returns:
        查询结果
    """
    if not neo4j_conn:
        raise HTTPException(status_code=503, detail="Neo4j 未连接")
    
    try:
        results = neo4j_conn.execute_query(query, parameters)
        return {
            "success": True,
            "data": results,
            "count": len(results)
        }
    except Exception as e:
        logger.error(f"查询执行失败: {e}")
        raise HTTPException(status_code=500, detail=f"查询执行失败: {str(e)}")


@app.get("/api/stats")
async def get_stats():
    """获取图谱统计信息"""
    if not neo4j_conn:
        raise HTTPException(status_code=503, detail="Neo4j 未连接")
    
    try:
        # 获取节点总数
        node_count_query = "MATCH (n) RETURN count(n) as count"
        node_result = neo4j_conn.execute_query(node_count_query)
        node_count = node_result[0]['count'] if node_result else 0
        
        # 获取关系总数
        rel_count_query = "MATCH ()-[r]->() RETURN count(r) as count"
        rel_result = neo4j_conn.execute_query(rel_count_query)
        rel_count = rel_result[0]['count'] if rel_result else 0
        
        # 获取标签列表
        labels_query = "CALL db.labels()"
        try:
            labels_result = neo4j_conn.execute_query(labels_query)
            labels = [item.get('label', '') for item in labels_result if 'label' in item]
        except:
            labels = []
        
        # 获取关系类型列表
        rel_types_query = "CALL db.relationshipTypes()"
        try:
            rel_types_result = neo4j_conn.execute_query(rel_types_query)
            rel_types = [item.get('relationshipType', '') for item in rel_types_result if 'relationshipType' in item]
        except:
            rel_types = []
        
        return {
            "success": True,
            "stats": {
                "nodes_count": node_count,
                "relationships_count": rel_count,
                "labels": labels,
                "relationship_types": rel_types
            }
        }
    except Exception as e:
        logger.error(f"获取统计信息失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

