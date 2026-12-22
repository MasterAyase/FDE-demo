"""登录与当前用户信息。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import User
from ..schemas import LoginIn, RegisterIn
from ..security import create_token, hash_password, verify_password
from ..serializers import user_dict

router = APIRouter(prefix="/api/auth", tags=["auth"])

# 注册时允许的角色白名单：只开放两种业务角色。
# 关键安全点：绝不让外部注册成 admin / park，否则任何人都能拿到管理员权限。
REGISTERABLE_ROLES = {"demander", "provider"}


@router.post("/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == body.username).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=400, detail="用户名或密码错误")
    token = create_token(user.id, user.role)
    return {"token": token, "user": user_dict(user)}


@router.post("/register")
def register(body: RegisterIn, db: Session = Depends(get_db)):
    username = body.username.strip()

    # 1) 角色白名单校验——防越权注册管理员
    if body.role not in REGISTERABLE_ROLES:
        raise HTTPException(status_code=400, detail="账号类型无效，只能注册需求方或接单方")

    # 2) 用户名唯一性校验（数据库也有 unique 约束，这里提前给出友好提示）
    if db.query(User).filter(User.username == username).first():
        raise HTTPException(status_code=400, detail="用户名已存在，请换一个")

    # 3) 建号：密码加盐哈希后存储，绝不存明文
    user = User(
        username=username,
        password_hash=hash_password(body.password),
        name=body.name.strip(),
        role=body.role,
        company=body.company.strip(),
        phone=body.phone.strip(),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        # 并发情况下两人同时注册同名，数据库的 unique 约束兜底
        db.rollback()
        raise HTTPException(status_code=400, detail="用户名已存在，请换一个")
    db.refresh(user)

    # 4) 注册完直接登录，返回和登录接口一样的结构，前端可复用
    token = create_token(user.id, user.role)
    return {"token": token, "user": user_dict(user)}


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return user_dict(user)
