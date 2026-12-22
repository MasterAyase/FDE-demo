"""接单方接口：订单大厅、接单、完成交付。"""
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import SUPER_ADMIN, require_roles
from ..models import Demand, Order, User
from ..serializers import order_dict

router = APIRouter(prefix="/api/orders", tags=["orders"])

provider_or_admin = require_roles("provider", "admin")


@router.get("")
def list_orders(
    status: Optional[str] = Query(default=None, description="订单状态过滤"),
    keyword: Optional[str] = Query(default=None, description="按标题/编号/类别搜索"),
    only_mine: bool = Query(default=False, description="只看我接的单"),
    user: User = Depends(provider_or_admin),
    db: Session = Depends(get_db),
):
    q = db.query(Order)
    if only_mine and user.role == "provider":
        q = q.filter(Order.provider_id == user.id)
    if status:
        q = q.filter(Order.status == status)
    if keyword:
        like = f"%{keyword}%"
        q = q.filter(
            (Order.title.like(like)) | (Order.order_no.like(like)) | (Order.category.like(like))
        )
    items = q.order_by(Order.id.desc()).all()
    return [order_dict(o) for o in items]


@router.get("/mine")
def my_orders(
    user: User = Depends(require_roles("provider")),
    db: Session = Depends(get_db),
):
    # 「我接的单」严格只看自己接的——管理员也不例外。
    # 管理员要看全平台订单，请去订单大厅列表或运营后台。
    items = (
        db.query(Order)
        .filter(Order.provider_id == user.id)
        .order_by(Order.id.desc())
        .all()
    )
    return [order_dict(o) for o in items]


@router.post("/{order_id}/take")
def take_order(
    order_id: int,
    user: User = Depends(require_roles("provider")),
    db: Session = Depends(get_db),
):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    if order.status != "open":
        raise HTTPException(status_code=400, detail="该订单已被接单或已结束")
    order.provider_id = user.id
    order.provider_name = user.name
    order.status = "in_progress"
    order.taken_at = datetime.now()
    db.commit()
    db.refresh(order)
    return order_dict(order)


@router.post("/{order_id}/complete")
def complete_order(
    order_id: int,
    user: User = Depends(require_roles("provider")),
    db: Session = Depends(get_db),
):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    if order.provider_id != user.id:
        raise HTTPException(status_code=403, detail="只能操作自己接的订单")
    if order.status != "in_progress":
        raise HTTPException(status_code=400, detail="只有进行中的订单可以完成")
    order.status = "completed"
    order.completed_at = datetime.now()
    db.commit()
    db.refresh(order)
    return order_dict(order)


@router.post("/{order_id}/accept")
def accept_order(
    order_id: int,
    user: User = Depends(require_roles("demander", "admin")),
    db: Session = Depends(get_db),
):
    """需求方确认收货：把已完成订单置为已验收，并把关联需求结案。

    校验三件事：订单存在、状态是已完成、操作者是这个需求的需求方
    （系统管理员可代确认）。确认后订单 accepted、需求 closed。
    """
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    if order.status != "completed":
        raise HTTPException(status_code=400, detail="只有已完成的订单才能确认收货")

    # 归属校验：找到订单关联的需求，普通需求方只能确认自己提的需求
    if user.role != SUPER_ADMIN:
        demand = db.get(Demand, order.demand_id) if order.demand_id else None
        if not demand or demand.created_by != user.id:
            raise HTTPException(status_code=403, detail="只能确认自己需求对应的订单")

    now = datetime.now()
    order.status = "accepted"
    order.accepted_at = now

    # 需求结案（如果有关联需求）
    if order.demand_id:
        demand = db.get(Demand, order.demand_id)
        if demand:
            demand.status = "closed"
            demand.updated_at = now

    db.commit()
    db.refresh(order)
    return order_dict(order)
