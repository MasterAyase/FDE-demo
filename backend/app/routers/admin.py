"""后台运营接口：数据看板、需求跟进、订单管理、开发者与社群。"""
from datetime import date, datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import require_roles
from ..models import Community, Demand, DemandIntent, Developer, Order, User
from ..schemas import CommunityCreateIn, DemandUpdateIn, OrderUpdateIn
from ..serializers import community_dict, demand_dict, developer_dict, intent_dict, order_dict

router = APIRouter(prefix="/api/admin", tags=["admin"])

admin_required = require_roles("admin")

DEMAND_STATUS = {"pending", "following", "matched", "closed"}
ORDER_STATUS = {"open", "in_progress", "completed", "accepted"}


@router.get("/dashboard")
def dashboard(user: User = Depends(admin_required), db: Session = Depends(get_db)):
    orders = db.query(Order).all()
    o_open = sum(1 for o in orders if o.status == "open")
    o_prog = sum(1 for o in orders if o.status == "in_progress")
    # 已完成 + 已验收都算交付完成
    o_done = sum(1 for o in orders if o.status in ("completed", "accepted"))
    o_amount = sum((o.amount or 0) for o in orders if o.status in ("completed", "accepted"))

    demands = db.query(Demand).all()
    d_pending = sum(1 for d in demands if d.status == "pending")
    d_following = sum(1 for d in demands if d.status == "following")
    d_matched = sum(1 for d in demands if d.status == "matched")
    d_closed = sum(1 for d in demands if d.status == "closed")

    developers = db.query(Developer).all()
    opc = sum(1 for d in developers if d.dev_type == "OPC")
    fde = sum(1 for d in developers if d.dev_type == "FDE")

    communities = db.query(Community).all()
    members = sum((c.member_count or 0) for c in communities)

    # 近 7 天新增订单趋势（在 Python 里按日期聚合，SQLite / MySQL 通用）
    today = date.today()
    days = [today - timedelta(days=i) for i in range(6, -1, -1)]
    bucket = {d: 0 for d in days}
    for o in orders:
        if o.created_at and o.created_at.date() in bucket:
            bucket[o.created_at.date()] += 1
    trend = [{"date": d.strftime("%m-%d"), "count": bucket[d]} for d in days]

    recent_demands = db.query(Demand).order_by(Demand.id.desc()).limit(5).all()
    recent_orders = db.query(Order).order_by(Order.id.desc()).limit(5).all()

    # ---- 平台活跃度指标（见设计文档第 8 节）----
    now = datetime.now()
    since30 = now - timedelta(days=30)
    demand_30d = sum(1 for d in demands if d.created_at and d.created_at >= since30)
    onboard_30d = sum(1 for dv in developers if dv.created_at and dv.created_at >= since30)

    # 近 6 个月需求与入驻趋势（含当月，格式 26-07）
    months = []
    y, m = now.year, now.month
    for _ in range(6):
        months.append((y, m))
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    months.reverse()

    def month_key(dt):
        return (dt.year, dt.month) if dt else None

    m_demand = {mk: 0 for mk in months}
    m_onboard = {mk: 0 for mk in months}
    for d in demands:
        mk = month_key(d.created_at)
        if mk in m_demand:
            m_demand[mk] += 1
    for dv in developers:
        mk = month_key(dv.created_at)
        if mk in m_onboard:
            m_onboard[mk] += 1
    monthly = [
        {"month": f"{yy % 100:02d}-{mm:02d}", "demands": m_demand[(yy, mm)], "onboards": m_onboard[(yy, mm)]}
        for yy, mm in months
    ]

    intent_total = db.query(DemandIntent).count()
    dispatched = [o for o in orders if o.provider_id]
    match_days = [
        (o.taken_at - o.created_at).total_seconds() / 86400
        for o in dispatched if o.taken_at and o.created_at
    ]
    responded = [
        (d.updated_at - d.created_at).total_seconds() / 3600
        for d in demands if d.updated_at and d.created_at
    ]

    # 活跃 OPC：近 30 天有接单动作的交付方占比；复派单率：接过多单交付方 / 有单交付方
    active_ids = {o.provider_id for o in dispatched if o.taken_at and o.taken_at >= since30}
    all_provider_ids = {o.provider_id for o in dispatched if o.provider_id}
    provider_total = db.query(User).filter(User.role == "provider").count()
    per_provider: dict[int, int] = {}
    for o in dispatched:
        per_provider[o.provider_id] = per_provider.get(o.provider_id, 0) + 1
    multi = sum(1 for c in per_provider.values() if c >= 2)

    activity = {
        "demand_30d": demand_30d,
        "onboard_30d": onboard_30d,
        "monthly": monthly,
        "match_calls": intent_total,
        "dispatch_count": len(dispatched),
        "active_opc_pct": round(len(active_ids) / provider_total * 100, 1) if provider_total else 0,
        "avg_match_days": round(sum(match_days) / len(match_days), 1) if match_days else 0,
        "review_hours": round(sum(responded) / len(responded), 1) if responded else 0,
        "redispatch_rate": round(multi / len(all_provider_ids) * 100, 1) if all_provider_ids else 0,
    }

    return {
        "orders": {
            "total": len(orders),
            "open": o_open,
            "in_progress": o_prog,
            "completed": o_done,
            "completed_amount": round(float(o_amount), 2),
        },
        "demands": {
            "total": len(demands),
            "pending": d_pending,
            "following": d_following,
            "matched": d_matched,
            "closed": d_closed,
        },
        "developers": {"total": len(developers), "opc": opc, "fde": fde},
        "communities": {"total": len(communities), "members": members},
        "trend": trend,
        "activity": activity,
        "recent_demands": [demand_dict(d) for d in recent_demands],
        "recent_orders": [order_dict(o) for o in recent_orders],
    }


@router.get("/demands")
def admin_list_demands(
    status: Optional[str] = Query(default=None),
    keyword: Optional[str] = Query(default=None),
    user: User = Depends(admin_required),
    db: Session = Depends(get_db),
):
    q = db.query(Demand)
    if status:
        q = q.filter(Demand.status == status)
    if keyword:
        like = f"%{keyword}%"
        q = q.filter(Demand.title.like(like) | Demand.company.like(like))
    items = q.order_by(Demand.id.desc()).all()
    return [demand_dict(d) for d in items]


@router.patch("/demands/{demand_id}")
def update_demand(
    demand_id: int,
    body: DemandUpdateIn,
    user: User = Depends(admin_required),
    db: Session = Depends(get_db),
):
    demand = db.get(Demand, demand_id)
    if not demand:
        raise HTTPException(status_code=404, detail="需求不存在")
    if body.status is not None:
        if body.status not in DEMAND_STATUS:
            raise HTTPException(status_code=400, detail="非法的需求状态")
        demand.status = body.status
    if body.remark is not None:
        demand.remark = body.remark
    demand.updated_at = datetime.now()
    db.commit()
    db.refresh(demand)
    return demand_dict(demand)


@router.get("/orders")
def admin_list_orders(
    status: Optional[str] = Query(default=None),
    user: User = Depends(admin_required),
    db: Session = Depends(get_db),
):
    q = db.query(Order)
    if status:
        q = q.filter(Order.status == status)
    items = q.order_by(Order.id.desc()).all()
    return [order_dict(o) for o in items]


@router.patch("/orders/{order_id}")
def update_order(
    order_id: int,
    body: OrderUpdateIn,
    user: User = Depends(admin_required),
    db: Session = Depends(get_db),
):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    if body.status is not None:
        if body.status not in ORDER_STATUS:
            raise HTTPException(status_code=400, detail="非法的订单状态")
        order.status = body.status
        if body.status == "completed":
            order.completed_at = datetime.now()
    db.commit()
    db.refresh(order)
    return order_dict(order)


@router.get("/intents")
def admin_list_intents(
    user: User = Depends(admin_required),
    db: Session = Depends(get_db),
):
    """后台意向待办：全平台需求方标记的意向人员，按时间倒序，运营刷新即见。"""
    items = db.query(DemandIntent).order_by(DemandIntent.id.desc()).all()
    return [intent_dict(i) for i in items]


@router.get("/ecosystem")
def ecosystem(user: User = Depends(admin_required), db: Session = Depends(get_db)):
    communities = db.query(Community).order_by(Community.id.asc()).all()
    developers = db.query(Developer).order_by(Developer.id.asc()).all()
    return {
        "communities": [community_dict(c) for c in communities],
        "developers": [developer_dict(d) for d in developers],
    }


@router.post("/communities")
def create_community(
    body: CommunityCreateIn,
    user: User = Depends(admin_required),
    db: Session = Depends(get_db),
):
    """管理员新增社群，首页「社群」数字随之 +1。"""
    community = Community(**body.model_dump(), created_at=datetime.now())
    db.add(community)
    db.commit()
    db.refresh(community)
    return community_dict(community)


@router.delete("/communities/{community_id}")
def delete_community(
    community_id: int,
    user: User = Depends(admin_required),
    db: Session = Depends(get_db),
):
    community = db.get(Community, community_id)
    if not community:
        raise HTTPException(status_code=404, detail="社群不存在")
    db.delete(community)
    db.commit()
    return {"ok": True}
