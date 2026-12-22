"""公开接口：首页门户数据（总体数字 + 业务流程 + 成功案例）。"""
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Case, Community, Demand, Developer, Order, ProcessStep, User
from ..serializers import case_dict, process_dict

router = APIRouter(prefix="/api/public", tags=["public"])


DONE_STATUSES = ("completed", "accepted")


def _order_case(o: Order) -> dict:
    """把一笔已交付订单转成首页案例，字段结构与 case_dict 保持一致。"""
    amount = o.amount or 0
    finished = o.completed_at or o.accepted_at or o.created_at
    return {
        "id": f"order-{o.id}",
        "title": o.title,
        "summary": o.description or "已完成交付，沉淀为成功案例。",
        "category": o.category or "项目交付",
        "company": o.company or "—",
        "result": f"交付金额 ¥{amount:,.0f}" if amount else "已完成交付",
        "tags": [t for t in (o.category, "已交付") if t],
        "created_at": finished.isoformat(timespec="seconds") if finished else None,
    }


@router.get("/home")
def home(db: Session = Depends(get_db)):
    # 开发者 = 已注册的接单方账号（真实数据，注册一个就 +1）
    developer_count = (
        db.query(func.count(User.id)).filter(User.role == "provider").scalar() or 0
    )
    # 社群 = 后台录入的社群数
    community_count = db.query(func.count(Community.id)).scalar() or 0
    order_total = db.query(func.count(Order.id)).scalar() or 0
    # 已验收订单同样是完成交付，一并计入
    done_statuses = DONE_STATUSES
    order_completed = (
        db.query(func.count(Order.id)).filter(Order.status.in_(done_statuses)).scalar() or 0
    )
    completed_amount = (
        db.query(func.coalesce(func.sum(Order.amount), 0))
        .filter(Order.status.in_(done_statuses))
        .scalar()
        or 0
    )
    # 服务企业数：订单中出现过的去重企业 + 需求中出现过的去重企业（去掉空值）
    order_companies = {
        c for (c,) in db.query(Order.company).distinct().all() if c
    }
    demand_companies = {
        c for (c,) in db.query(Demand.company).distinct().all() if c
    }
    enterprise_count = len(order_companies | demand_companies)

    steps = db.query(ProcessStep).order_by(ProcessStep.step_no.asc()).all()

    # 案例 = 已交付订单自动沉淀 + 后台手动录入的 cases，订单案例排在前面。
    # 这样用户走完一单（completed 或 accepted），首页案例立刻多一条。
    done_orders = (
        db.query(Order)
        .filter(Order.status.in_(DONE_STATUSES))
        .order_by(Order.id.desc())
        .all()
    )
    manual_cases = db.query(Case).order_by(Case.id.desc()).all()
    cases = [_order_case(o) for o in done_orders] + [case_dict(c) for c in manual_cases]

    # ---- 供需丰富度看板（平台供需资产统计，见设计文档第 8 节）----
    demands_all = db.query(Demand).all()
    developers_all = db.query(Developer).all()
    provider_users = db.query(User).filter(User.role == "provider").all()

    # 条线覆盖：需求 + 订单出现过的去重类别
    lines = {d.category for d in demands_all if d.category}
    lines |= {o.category for o in db.query(Order).all() if o.category}

    # 能力标签覆盖：接单方账号的擅长领域去重
    tags: set[str] = set()
    for u in provider_users:
        tags.update(t.strip() for t in (u.skills or "").split(",") if t.strip())

    # 行业场景覆盖：案例标签去重（订单沉淀案例的"已交付"不算行业）
    industries: set[str] = set()
    for c in cases:
        industries.update(t for t in c.get("tags") or [] if t and t != "已交付")

    # 认证等级分布：以开发者评分分档（>=4.8 金牌 / >=4.5 银牌 / 其余铜牌）
    cert = {"金牌": 0, "银牌": 0, "铜牌": 0}
    for dv in developers_all:
        r = dv.rating or 0
        cert["金牌" if r >= 4.8 else "银牌" if r >= 4.5 else "铜牌"] += 1
    cert_dist = [{"label": k, "count": v} for k, v in cert.items()]

    # 预算分层分布：取需求预算中值分档，未填归入"面议"
    budget_buckets = [("5万以下", 0, 50000), ("5-10万", 50000, 100000),
                      ("10-20万", 100000, 200000), ("20万以上", 200000, None)]
    budget_dist = {label: 0 for label, _, _ in budget_buckets}
    budget_dist["面议"] = 0
    for dm in demands_all:
        vals = [v for v in (dm.budget_min, dm.budget_max) if v]
        if not vals:
            budget_dist["面议"] += 1
            continue
        mid = sum(vals) / len(vals)
        for label, lo, hi in budget_buckets:
            if mid >= lo and (hi is None or mid < hi):
                budget_dist[label] += 1
                break
    budget_dist = [{"label": k, "count": v} for k, v in budget_dist.items() if v]

    # 地域分布：开发者所在城市 TOP5
    city_counter: dict[str, int] = {}
    for dv in developers_all:
        if dv.city:
            city_counter[dv.city] = city_counter.get(dv.city, 0) + 1
    city_dist = [
        {"label": k, "count": v}
        for k, v in sorted(city_counter.items(), key=lambda x: -x[1])[:5]
    ]

    richness = {
        "enterprises": enterprise_count,
        "providers": len(provider_users),
        "lines": len(lines),
        "tags": len(tags),
        "industries": len(industries),
        "case_count": len(cases),
        "cert_dist": cert_dist,
        "budget_dist": budget_dist,
        "city_dist": city_dist,
    }

    return {
        "stats": {
            "developers": developer_count,
            "communities": community_count,
            "total_orders": order_total,
            "completed_orders": order_completed,
            "enterprises": enterprise_count,
            "completed_amount": round(float(completed_amount), 2),
            "success_rate": round(order_completed / order_total * 100, 1)
            if order_total
            else 0,
        },
        "process": [process_dict(s) for s in steps],
        "cases": cases,
        "richness": richness,
    }
