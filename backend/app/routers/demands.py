"""需求方接口：提交需求、查看我的需求。"""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import require_roles
from ..models import Demand, DemandIntent, Order, User
from ..schemas import DemandCreateIn, IntentSubmitIn
from ..serializers import demand_dict, intent_dict, recommended_provider_dict

router = APIRouter(prefix="/api/demands", tags=["demands"])

demander_required = require_roles("demander")


@router.post("")
def create_demand(
    body: DemandCreateIn,
    user: User = Depends(demander_required),
    db: Session = Depends(get_db),
):
    if body.budget_min and body.budget_max and body.budget_min > body.budget_max:
        raise HTTPException(status_code=400, detail="预算下限不能大于预算上限")
    data = body.model_dump()
    demand = Demand(
        **data,
        status="pending",
        created_by=user.id,
    )
    db.add(demand)
    db.flush()  # 先拿到 demand.id，用于关联订单

    # 需求提交后自动生成一笔待接单订单，让接单方能在订单大厅看到。
    # 订单号按年份递增：ORD-2026-0001、ORD-2026-0002 ...
    year = datetime.now().year
    prefix = f"ORD-{year}-"
    max_no = (
        db.query(func.max(Order.order_no))
        .filter(Order.order_no.like(f"{prefix}%"))
        .scalar()
    )
    seq = int(max_no.replace(prefix, "")) + 1 if max_no else 1

    # 预算取上限，没有预算则为 0
    amount = data.get("budget_max") or data.get("budget_min") or 0
    order = Order(
        order_no=f"{prefix}{seq:04d}",
        title=data.get("title", ""),
        description=data.get("description", ""),
        category=data.get("category", ""),
        company=data.get("company", ""),
        amount=amount,
        status="open",
        demand_id=demand.id,
    )
    db.add(order)

    db.commit()
    db.refresh(demand)
    return demand_dict(demand)


@router.get("/mine")
def my_demands(
    user: User = Depends(demander_required),
    db: Session = Depends(get_db),
):
    # 「我的需求」严格只看自己提交的——管理员也不例外。
    # 管理员要看全平台需求，请去运营后台的 /api/admin/demands。
    items = (
        db.query(Demand)
        .filter(Demand.created_by == user.id)
        .order_by(Demand.id.desc())
        .all()
    )
    return [demand_dict(d) for d in items]


@router.get("/{demand_id}/recommended")
def recommended_providers(
    demand_id: int,
    user: User = Depends(demander_required),
    db: Session = Depends(get_db),
):
    """交付人员推荐名单：按需求类别匹配擅长领域，匹配者优先，其余兜底列出。"""
    demand = db.get(Demand, demand_id)
    if not demand:
        raise HTTPException(status_code=404, detail="需求不存在")
    if demand.created_by != user.id:
        raise HTTPException(status_code=403, detail="只能查看自己需求的推荐名单")

    providers = db.query(User).filter(User.role == "provider").order_by(User.id.asc()).all()
    category = (demand.category or "").strip()

    def is_matched(p: User) -> bool:
        # 擅长领域是逗号分隔的类别串，完全相等才算匹配（避免"网站"误命中"网站开发"）
        skills = [s.strip() for s in (p.skills or "").split(",") if s.strip()]
        return bool(category) and category in skills

    # 匹配的排前面，其余兜底也列出（保证列表不为空）
    ordered = sorted(providers, key=lambda p: (not is_matched(p), p.id))
    return [recommended_provider_dict(p, is_matched(p)) for p in ordered]


@router.get("/{demand_id}/intents")
def get_my_intents(
    demand_id: int,
    user: User = Depends(demander_required),
    db: Session = Depends(get_db),
):
    """需求方查看自己某条需求已选的意向人员。"""
    demand = db.get(Demand, demand_id)
    if not demand:
        raise HTTPException(status_code=404, detail="需求不存在")
    if demand.created_by != user.id:
        raise HTTPException(status_code=403, detail="只能查看自己需求的意向")
    items = (
        db.query(DemandIntent)
        .filter(DemandIntent.demand_id == demand_id, DemandIntent.created_by == user.id)
        .order_by(DemandIntent.id.asc())
        .all()
    )
    return [intent_dict(i) for i in items]


@router.post("/{demand_id}/intents")
def submit_intents(
    demand_id: int,
    body: IntentSubmitIn,
    user: User = Depends(demander_required),
    db: Session = Depends(get_db),
):
    """提交意向：覆盖式保存（先删旧意向再插新的），只能操作自己的需求。"""
    demand = db.get(Demand, demand_id)
    if not demand:
        raise HTTPException(status_code=404, detail="需求不存在")
    if demand.created_by != user.id:
        raise HTTPException(status_code=403, detail="只能为自己发布的需求选择意向人员")

    # 去重且只保留真实存在的 provider，防止乱传 id
    ids = list(dict.fromkeys(body.provider_ids))
    valid_ids = set()
    if ids:
        valid_ids = {
            u.id for u in db.query(User).filter(User.id.in_(ids), User.role == "provider").all()
        }

    # 覆盖式：删掉该需求由本人标记的全部旧意向
    db.query(DemandIntent).filter(
        DemandIntent.demand_id == demand_id, DemandIntent.created_by == user.id
    ).delete(synchronize_session=False)

    for pid in valid_ids:
        db.add(DemandIntent(demand_id=demand_id, provider_id=pid, created_by=user.id))
    db.commit()

    items = (
        db.query(DemandIntent)
        .filter(DemandIntent.demand_id == demand_id, DemandIntent.created_by == user.id)
        .order_by(DemandIntent.id.asc())
        .all()
    )
    return [intent_dict(i) for i in items]


@router.get("/{demand_id}")
def demand_detail(
    demand_id: int,
    user: User = Depends(require_roles("demander", "admin")),
    db: Session = Depends(get_db),
):
    demand = db.get(Demand, demand_id)
    if not demand:
        raise HTTPException(status_code=404, detail="需求不存在")
    if user.role == "demander" and demand.created_by != user.id:
        raise HTTPException(status_code=403, detail="只能查看自己的需求")
    return demand_dict(demand)
