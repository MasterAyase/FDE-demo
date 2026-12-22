"""Pydantic 请求体模型（只定义接口的入参校验）。"""
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class LoginIn(BaseModel):
    username: str
    password: str


class RegisterIn(BaseModel):
    """注册入参：role 只接受 demander / provider，其他值后端一律拒绝。"""
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=100)
    name: str = Field(min_length=1, max_length=50)
    company: str = ""
    phone: str = ""
    role: str = "demander"


class DemandCreateIn(BaseModel):
    title: str = Field(min_length=2, max_length=100)
    category: str = ""
    description: str = ""
    budget_min: Optional[float] = None
    budget_max: Optional[float] = None
    deadline: str = ""
    company: str = ""
    contact_name: str = Field(min_length=1, max_length=50)
    contact_phone: str = ""
    contact_wechat: str = ""
    contact_email: str = ""

    @field_validator("contact_phone")
    @classmethod
    def check_phone(cls, v: str) -> str:
        # 必填且必须是 11 位纯数字
        if not v or not v.isdigit() or len(v) != 11:
            raise ValueError("手机号必须是 11 位数字")
        return v


class IntentSubmitIn(BaseModel):
    """提交意向：provider_ids 为选中的交付人员 id 列表，可为空（清空意向）。"""
    provider_ids: list[int] = Field(default_factory=list)


class DemandUpdateIn(BaseModel):
    status: Optional[str] = None
    remark: Optional[str] = None


class OrderUpdateIn(BaseModel):
    status: Optional[str] = None


class CommunityCreateIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str = ""
    city: str = ""
    member_count: int = 0
