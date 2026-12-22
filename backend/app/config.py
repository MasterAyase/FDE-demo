"""全局配置。

默认使用 SQLite（零配置、一个文件），方便本地演示。
以后切换 MySQL 只需要设置环境变量 DATABASE_URL，比如：
    DATABASE_URL=mysql+pymysql://root:password@127.0.0.1:3306/park_platform
业务代码一行都不用改。
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# 数据库连接串
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR / 'park.db'}")

# JWT 配置（生产环境务必通过环境变量覆盖 JWT_SECRET）
JWT_SECRET = os.getenv("JWT_SECRET", "park-platform-dev-secret-please-change")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 60 * 24 * 7  # 登录有效期 7 天

# 允许跨域的前端地址（开发时 Vite 默认 5173 端口）
CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
).split(",")
