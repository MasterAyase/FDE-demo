"""把数据库对象转成接口返回的字典（统一格式）。"""
from datetime import datetime


def _dt(value: datetime | None) -> str | None:
    return value.isoformat(timespec="seconds") if value else None


def user_dict(u) -> dict:
    return {
        "id": u.id,
        "username": u.username,
        "name": u.name,
        "role": u.role,
        "company": u.company or "",
        "phone": u.phone or "",
        "created_at": _dt(u.created_at),
    }


def community_dict(c) -> dict:
    return {
        "id": c.id,
        "name": c.name,
        "description": c.description or "",
        "city": c.city or "",
        "member_count": c.member_count or 0,
    }


def developer_dict(d) -> dict:
    return {
        "id": d.id,
        "name": d.name,
        "dev_type": d.dev_type,
        "skills": d.skills or "",
        "city": d.city or "",
        "years": d.years or 0,
        "community_id": d.community_id,
        "rating": d.rating or 0,
    }


def process_dict(p) -> dict:
    return {
        "id": p.id,
        "step_no": p.step_no,
        "title": p.title,
        "description": p.description or "",
    }


def case_dict(c) -> dict:
    return {
        "id": c.id,
        "title": c.title,
        "summary": c.summary or "",
        "category": c.category or "",
        "company": c.company or "",
        "result": c.result or "",
        "tags": [t for t in (c.tags or "").split(",") if t],
        "created_at": _dt(c.created_at),
    }


def demand_dict(d) -> dict:
    return {
        "id": d.id,
        "title": d.title,
        "category": d.category or "",
        "description": d.description or "",
        "budget_min": d.budget_min,
        "budget_max": d.budget_max,
        "deadline": d.deadline or "",
        "company": d.company or "",
        "contact_name": d.contact_name or "",
        "contact_phone": d.contact_phone or "",
        "contact_wechat": d.contact_wechat or "",
        "contact_email": d.contact_email or "",
        "status": d.status,
        "remark": d.remark or "",
        "created_by": d.created_by,
        "created_at": _dt(d.created_at),
        "updated_at": _dt(d.updated_at),
        # 需求方标记的意向交付人员
        "intents": [intent_dict(i) for i in d.intents],
        # 关联订单：需求方据此判断能否确认收货（没有订单则为 None）
        "order": (
            {
                "id": d.order.id,
                "order_no": d.order.order_no,
                "status": d.order.status,
                "provider_name": d.order.provider_name or "",
                "completed_at": _dt(d.order.completed_at),
                "accepted_at": _dt(d.order.accepted_at),
            }
            if d.order
            else None
        ),
    }


def recommended_provider_dict(u, matched: bool) -> dict:
    """意向推荐卡片：交付人员基本信息 + 是否匹配当前需求类别。"""
    return {
        "id": u.id,
        "name": u.name or "",
        "company": u.company or "",
        "skills": [s.strip() for s in (u.skills or "").split(",") if s.strip()],
        "matched": matched,
    }


def intent_dict(i) -> dict:
    """意向待办记录：带出需求、需求方、被选中的交付人员。"""
    return {
        "id": i.id,
        "demand_id": i.demand_id,
        "demand_title": i.demand.title if i.demand else "",
        "demand_category": i.demand.category if i.demand else "",
        "provider_id": i.provider_id,
        "provider_name": i.provider.name if i.provider else "",
        "provider_company": i.provider.company if i.provider else "",
        "provider_skills": i.provider.skills if i.provider else "",
        "requester_id": i.created_by,
        "requester_name": i.requester.name if i.requester else "",
        "requester_company": i.requester.company if i.requester else "",
        "created_at": _dt(i.created_at),
    }


def order_dict(o) -> dict:
    # 联系方式存在需求单上，订单通过 demand_id 关联过来；老订单可能没有关联需求。
    d = o.demand
    return {
        "id": o.id,
        "order_no": o.order_no,
        "title": o.title,
        "description": o.description or "",
        "category": o.category or "",
        "company": o.company or "",
        "amount": o.amount or 0,
        "status": o.status,
        "demand_id": o.demand_id,
        "provider_id": o.provider_id,
        "provider_name": o.provider_name or "",
        # 需求方联系方式（供接单方在订单详情里查看）
        "contact_name": (d.contact_name if d else "") or "",
        "contact_phone": (d.contact_phone if d else "") or "",
        "contact_wechat": (d.contact_wechat if d else "") or "",
        "contact_email": (d.contact_email if d else "") or "",
        "created_at": _dt(o.created_at),
        "taken_at": _dt(o.taken_at),
        "completed_at": _dt(o.completed_at),
        "accepted_at": _dt(o.accepted_at),
    }
