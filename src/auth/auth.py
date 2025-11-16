"""
认证模块：处理用户登录和权限管理
"""
from typing import Optional, Dict
import hashlib
from datetime import datetime, timedelta
import secrets

# 预定义用户账号
USERS = {
    "wolkenvision0001": {
        "password": "wolkenvisionwetrust",
        "role": "admin",
        "username": "wolkenvision0001"
    },
    "Bangkin": {
        "password": "123789789zjj",
        "role": "user",
        "username": "Bangkin"
    }
}

# 简单的会话管理（生产环境应使用Redis或数据库）
sessions: Dict[str, Dict] = {}


def hash_password(password: str) -> str:
    """简单的密码哈希（生产环境应使用bcrypt）"""
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password: str, hashed: str) -> bool:
    """验证密码"""
    return hash_password(password) == hashed


def create_session(username: str) -> str:
    """创建会话"""
    session_token = secrets.token_urlsafe(32)
    sessions[session_token] = {
        "username": username,
        "role": USERS[username]["role"],
        "created_at": datetime.now()
    }
    return session_token


def get_session(session_token: str) -> Optional[Dict]:
    """获取会话信息"""
    if session_token in sessions:
        session = sessions[session_token]
        # 检查会话是否过期（24小时）
        if datetime.now() - session["created_at"] < timedelta(hours=24):
            return session
        else:
            del sessions[session_token]
    return None


def verify_login(username: str, password: str) -> Optional[Dict]:
    """验证登录"""
    if username in USERS:
        # 直接比较密码（简单验证，生产环境应使用哈希）
        if USERS[username]["password"] == password:
            return {
                "username": username,
                "role": USERS[username]["role"]
            }
    return None


def logout(session_token: str):
    """登出"""
    if session_token in sessions:
        del sessions[session_token]

