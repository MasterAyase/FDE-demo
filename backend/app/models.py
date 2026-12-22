"""数据库模型（表结构）。

角色 role：park 门户展示 / admin 系统管理员 / demander 需求方 / provider 接单方
需求状态：pending 待跟进 / following 跟进中 / matched 已匹配 / closed 已关闭
订单状态：open 待接单 / in_progress 进行中 / completed 已完成
开发者类型 dev_type：OPC 独立开发者（一人公司）/ FDE 前沿部署工程师
"""
from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(50), nullable=False)
    role = Column(String(20), nullable=False, default="demander")
    company = Column(String(100), default="")
    phone = Column(String(30), default="")
    email = Column(String(100), default="")
    skills = Column(String(200), default="")  # 擅长领域（逗号分隔的需求类别），用于意向推荐
    created_at = Column(DateTime, default=datetime.now)


class Community(Base):
    """开发者社群。"""
    __tablename__ = "communities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, default="")
    city = Column(String(50), default="")
    member_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now)


class Developer(Base):
    """开发者库：OPC（独立开发者/一人公司）与 FDE（前沿部署工程师）。"""
    __tablename__ = "developers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    dev_type = Column(String(10), nullable=False, default="OPC")
    skills = Column(String(200), default="")
    city = Column(String(50), default="")
    years = Column(Integer, default=0)
    community_id = Column(Integer, ForeignKey("communities.id"), nullable=True)
    rating = Column(Float, default=5.0)
    created_at = Column(DateTime, default=datetime.now)


class ProcessStep(Base):
    """首页展示的业务流程步骤。"""
    __tablename__ = "process_steps"

    id = Column(Integer, primary_key=True, index=True)
    step_no = Column(Integer, nullable=False)
    title = Column(String(50), nullable=False)
    description = Column(Text, default="")


class Case(Base):
    """成功案例。"""
    __tablename__ = "cases"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    summary = Column(Text, default="")
    category = Column(String(50), default="")
    company = Column(String(100), default="")
    result = Column(String(100), default="")
    tags = Column(String(200), default="")  # 逗号分隔
    created_at = Column(DateTime, default=datetime.now)


class Demand(Base):
    """需求单：需求方提交，后台跟进。"""
    __tablename__ = "demands"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    category = Column(String(50), default="")
    description = Column(Text, default="")
    budget_min = Column(Float, nullable=True)
    budget_max = Column(Float, nullable=True)
    deadline = Column(String(30), default="")
    company = Column(String(100), default="")
    contact_name = Column(String(50), default="")
    contact_phone = Column(String(30), default="")
    contact_wechat = Column(String(50), default="")  # 微信号（选填）
    contact_email = Column(String(100), default="")  # 邮箱（选填）
    status = Column(String(20), default="pending")
    remark = Column(Text, default="")  # 运营跟进备注
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, nullable=True)

    # 一个需求对应一笔订单（订单表的 demand_id 指回来），用于需求方列表带出订单状态
    order = relationship("Order", back_populates="demand", uselist=False)
    # 需求方标记的意向交付人员
    intents = relationship("DemandIntent", back_populates="demand", cascade="all, delete-orphan")


class DemandIntent(Base):
    """需求意向：需求方在发布需求后勾选的意向交付人员（标记意向，不影响订单大厅）。"""
    __tablename__ = "demand_intents"

    id = Column(Integer, primary_key=True, index=True)
    demand_id = Column(Integer, ForeignKey("demands.id"), nullable=False, index=True)
    provider_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # 意向交付人员
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)  # 需求方本人
    created_at = Column(DateTime, default=datetime.now)

    demand = relationship("Demand", back_populates="intents")
    provider = relationship("User", foreign_keys=[provider_id])
    requester = relationship("User", foreign_keys=[created_by])


class Order(Base):
    """订单：进入订单大厅，接单方可接单。"""
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_no = Column(String(40), unique=True, nullable=False)
    title = Column(String(100), nullable=False)
    description = Column(Text, default="")
    category = Column(String(50), default="")
    company = Column(String(100), default="")
    amount = Column(Float, default=0)
    status = Column(String(20), default="open")
    demand_id = Column(Integer, ForeignKey("demands.id"), nullable=True)
    provider_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    provider_name = Column(String(50), default="")
    created_at = Column(DateTime, default=datetime.now)
    taken_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    accepted_at = Column(DateTime, nullable=True)  # 需求方确认收货时间

    # 与需求表双向关联
    demand = relationship("Demand", back_populates="order")
