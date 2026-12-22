"""接口依赖：从请求头解析当前登录用户，并校验角色权限。"""
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .database import get_db
from .models import User
from .security import decode_token

# 系统管理员：自动拥有全部角色权限（菜单与接口的超级管理员）
SUPER_ADMIN = "admin"

# auto_error=False：没带 token 时返回 None，方便自己给出中文错误提示
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    cred: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if cred is None:
        raise HTTPException(status_code=401, detail="未登录或登录已失效")
    payload = decode_token(cred.credentials)
    if not payload:
        raise HTTPException(status_code=401, detail="登录已过期，请重新登录")
    user = db.get(User, int(payload.get("sub", 0)))
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在")
    return user


def require_roles(*roles: str):
    """生成一个依赖：要求当前用户属于指定角色之一。"""

    def checker(user: User = Depends(get_current_user)) -> User:
        # 系统管理员放行一切角色校验，其余角色按白名单判断
        if user.role == SUPER_ADMIN or user.role in roles:
            return user
        raise HTTPException(status_code=403, detail="当前账号没有权限执行此操作")

    return checker
