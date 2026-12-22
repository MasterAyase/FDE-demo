"""数据库连接与会话管理（SQLAlchemy）。"""
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker

from .config import DATABASE_URL

# SQLite 需要 check_same_thread=False，MySQL 不需要
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI 依赖：每个请求拿一个数据库会话，用完关闭。"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def ensure_columns():
    """轻量迁移：给旧库补齐新增的列，避免 create_all 不升级已有表的问题。

    create_all 只会建不存在的表，不会给已有表加列。这里逐表检查新增列，
    没有就 ALTER，保证老库升级不丢数据。新增列时记得在这里登记。
    """
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())
    if not tables:
        return  # 表还不存在，create_all 会按新模型建好

    # 需要补的列：表名 -> [(列名, SQLite 类型), ...]
    additions = {
        "orders": [("accepted_at", "DATETIME")],
        "demands": [
            ("contact_wechat", "VARCHAR(50)"),
            ("contact_email", "VARCHAR(100)"),
        ],
        "users": [("skills", "VARCHAR(200)")],
    }
    with engine.begin() as conn:
        for table, columns in additions.items():
            if table not in tables:
                continue
            existing = {col["name"] for col in inspector.get_columns(table)}
            for name, coltype in columns:
                if name not in existing:
                    conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {coltype}"))

        # 给已有 provider 账号初始化擅长领域，供需求方意向推荐使用。
        # 只填空的（skills 为空），不覆盖用户后来自己改过的值。
        if "users" in tables:
            defaults = {
                "provider": "网站开发,Web 系统,小程序开发",
                "provider2": "数据可视化,AI 开发,物联网",
                "测试2": "移动端开发,工业软件",
            }
            for username, skills in defaults.items():
                conn.execute(
                    text("UPDATE users SET skills = :s WHERE username = :u AND (skills IS NULL OR skills = '')"),
                    {"s": skills, "u": username},
                )
            # 其余 provider 兜底一个通用标签，保证推荐列表不为空
            conn.execute(
                text("UPDATE users SET skills = :s WHERE role = 'provider' AND (skills IS NULL OR skills = '')"),
                {"s": "其他"},
            )

