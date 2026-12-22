"""初始化演示数据。

首次启动时会往空数据库里灌一批演示数据：
- 4 类角色的演示账号
- 5 个开发者社群、36 位 OPC/FDE 开发者
- 6 条需求（不同跟进状态）、14 笔订单（待接单/进行中/已完成）
- 6 个成功案例、6 个业务流程步骤

想重置演示数据：删掉 backend/data/park.db 再重启后端即可。
"""
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from .models import Case, Community, Demand, Developer, Order, ProcessStep, User
from .security import hash_password


def seed_data(db: Session) -> None:
    # 已有用户说明初始化过了，不重复灌数据
    if db.query(User).count() > 0:
        return

    now = datetime.now()

    # ---------- 1. 演示账号 ----------
    users = [
        User(username="admin", password_hash=hash_password("admin123"), name="平台管理员", role="admin", company="平台管理中心", phone="13800000001"),
        User(username="park", password_hash=hash_password("park123"), name="门户演示", role="park", company="示例单位", phone="13800000002"),
        User(username="demander", password_hash=hash_password("demand123"), name="张伟", role="demander", company="星辰科技有限公司", phone="13800000003"),
        User(username="demander2", password_hash=hash_password("demand123"), name="刘芳", role="demander", company="云帆智能装备", phone="13800000004"),
        User(username="provider", password_hash=hash_password("provider123"), name="李明", role="provider", company="独立开发者", phone="13800000005", skills="网站开发,Web 系统,小程序开发"),
        User(username="provider2", password_hash=hash_password("provider123"), name="王强", role="provider", company="远航软件工作室", phone="13800000006", skills="数据可视化,AI 开发,物联网"),
    ]
    db.add_all(users)
    db.flush()

    # ---------- 2. 开发者社群 ----------
    communities = [
        Community(name="AI 开发者社群", description="聚焦 AI 应用落地与智能体开发", city="杭州", member_count=128, created_at=now - timedelta(days=120)),
        Community(name="产业数字化社群", description="制造业数字化转型经验交流", city="杭州", member_count=96, created_at=now - timedelta(days=100)),
        Community(name="前端技术社群", description="Vue / React 与小程序的实践社区", city="上海", member_count=74, created_at=now - timedelta(days=80)),
        Community(name="数据可视化社群", description="数据大屏与 BI 分析交流", city="深圳", member_count=52, created_at=now - timedelta(days=60)),
        Community(name="创业技术合伙人社群", description="独立开发者与一人公司互助", city="北京", member_count=88, created_at=now - timedelta(days=45)),
    ]
    db.add_all(communities)
    db.flush()

    # ---------- 3. 开发者库（OPC 24 人 / FDE 12 人） ----------
    names = [
        "陈晨", "周航", "吴迪", "郑楠", "孙悦", "马超", "朱琳", "胡杨", "郭靖", "何静", "高远", "林夕",
        "罗宾", "梁静", "宋哲", "唐宇", "许薇", "邓超", "冯雪", "曹阳", "彭博", "袁泉", "蒋雯", "蔡明",
        "潘越", "田甜", "董浩", "余波", "苏晴", "叶青", "吕行", "魏然", "江涛", "傅雷", "沈默", "韩梅",
    ]
    skills_pool = [
        "Java · SpringCloud", "Python · 数据分析", "Vue3 · 小程序", "Go · 微服务",
        "React · Node.js", "AI 应用开发", "数据可视化", "IoT 嵌入式",
        "Android · iOS", "DevOps · 云原生",
    ]
    cities = ["杭州", "上海", "深圳", "北京", "成都", "南京", "苏州", "武汉"]
    developers = []
    for i, name in enumerate(names):
        developers.append(
            Developer(
                name=name,
                dev_type="FDE" if i % 3 == 0 else "OPC",
                skills=skills_pool[i % len(skills_pool)],
                city=cities[i % len(cities)],
                years=3 + (i * 5) % 9,
                community_id=communities[i % len(communities)].id,
                rating=round(4.6 + (i % 5) * 0.1, 1),
                created_at=now - timedelta(days=200 - i * 4),
            )
        )
    db.add_all(developers)
    db.flush()

    # ---------- 4. 需求单 ----------
    demander, demander2 = users[2], users[3]
    demands = [
        Demand(title="企业官网改版与品牌升级", category="网站开发", description="现有官网风格老旧，需要重新设计并适配移动端，包含产品展示、新闻动态、在线留言。", budget_min=30000, budget_max=60000, deadline="2026-02-28", company="星辰科技有限公司", contact_name="张伟", contact_phone="13800000003", status="following", remark="已联系客户，需求范围已确认，等待报价方案", created_by=demander.id, created_at=now - timedelta(days=6), updated_at=now - timedelta(days=5)),
        Demand(title="销售数据可视化大屏", category="数据可视化", description="需要在办公区大屏展示销售、回款、区域分布等实时数据。", budget_min=50000, budget_max=90000, deadline="2026-03-15", company="星辰科技有限公司", contact_name="张伟", contact_phone="13800000003", status="pending", created_by=demander.id, created_at=now - timedelta(days=2)),
        Demand(title="AI 智能客服接入", category="AI 开发", description="基于企业知识库搭建智能客服，接入公众号与官网。", budget_min=40000, budget_max=80000, deadline="2026-03-01", company="星辰科技有限公司", contact_name="张伟", contact_phone="13800000003", status="closed", remark="客户计划调整，项目暂缓", created_by=demander.id, created_at=now - timedelta(days=18), updated_at=now - timedelta(days=9)),
        Demand(title="设备巡检 App 开发", category="移动端开发", description="车间设备巡检打卡、故障上报、工单流转，需要 Android 与 iOS 双端。", budget_min=60000, budget_max=100000, deadline="2026-03-20", company="云帆智能装备", contact_name="刘芳", contact_phone="13800000004", status="matched", remark="已匹配开发者，进入开发阶段", created_by=demander2.id, created_at=now - timedelta(days=12), updated_at=now - timedelta(days=4)),
        Demand(title="仓库管理系统", category="Web 系统", description="原料入库、出库、盘点、批次追溯，支持条码扫描。", budget_min=45000, budget_max=80000, deadline="2026-04-01", company="云帆智能装备", contact_name="刘芳", contact_phone="13800000004", status="following", remark="已联系客户，待确认功能清单", created_by=demander2.id, created_at=now - timedelta(days=4), updated_at=now - timedelta(days=1)),
        Demand(title="生产 MES 轻量化改造", category="工业软件", description="在现有产线基础上做轻量 MES，重点做报工与质量追溯。", budget_min=80000, budget_max=150000, deadline="2026-05-01", company="云帆智能装备", contact_name="刘芳", contact_phone="13800000004", status="pending", created_by=demander2.id, created_at=now - timedelta(days=1)),
    ]
    db.add_all(demands)
    db.flush()

    # ---------- 5. 订单 ----------
    provider, provider2 = users[4], users[5]

    def order(order_no, title, category, company, amount, status, created_days_ago, provider_user=None, taken_days_ago=None, completed_days_ago=None, description=""):
        return Order(
            order_no=order_no,
            title=title,
            description=description,
            category=category,
            company=company,
            amount=amount,
            status=status,
            provider_id=provider_user.id if provider_user else None,
            provider_name=provider_user.name if provider_user else "",
            created_at=now - timedelta(days=created_days_ago),
            taken_at=(now - timedelta(days=taken_days_ago)) if taken_days_ago is not None else None,
            completed_at=(now - timedelta(days=completed_days_ago)) if completed_days_ago is not None else None,
        )

    orders = [
        # 待接单（接单方能在订单大厅看到的）
        order("ORD-2026-1001", "招商小程序开发", "小程序开发", "门户演示", 88000, "open", 1, description="招商政策展示、企业入驻申请、单位导览。"),
        order("ORD-2026-1002", "物流调度数据大屏", "数据可视化", "恒达物流", 65000, "open", 2, description="车辆位置、在途订单、异常预警一屏展示。"),
        order("ORD-2026-1003", "AI 合同审查助手", "AI 开发", "智联科技", 120000, "open", 3, description="上传合同自动识别风险条款并给出修改建议。"),
        order("ORD-2026-1004", "智慧农业灌溉控制平台", "物联网", "青禾农业", 95000, "open", 4, description="土壤湿度采集、远程阀门控制、灌溉计划管理。"),
        order("ORD-2026-1005", "企业招聘小程序", "小程序开发", "云帆电商", 45000, "open", 5, description="职位发布、在线投递、面试通知。"),
        # 进行中
        order("ORD-2026-1006", "供应链管理系统升级", "Web 系统", "汇通供应链", 150000, "in_progress", 10, provider, 3, description="订单协同、库存共享、对账结算模块升级。"),
        order("ORD-2026-1007", "设备巡检 App 开发", "移动端开发", "云帆智能装备", 78000, "in_progress", 8, provider2, 2, description="巡检打卡、故障上报、工单流转，双端交付。"),
        order("ORD-2026-1008", "客户 CRM 系统", "Web 系统", "蓝海水务", 110000, "in_progress", 12, provider, 5, description="客户档案、跟进记录、合同回款管理。"),
        order("ORD-2026-1009", "电商独立站重构", "Web 系统", "木棉文创", 92000, "in_progress", 9, provider2, 4, description="海外独立站前端重构，提升首屏速度与下单转化。"),
        # 已完成
        order("ORD-2026-1010", "政务服务小程序", "小程序开发", "示范区管委会", 68000, "completed", 40, provider, 36, 12, "掌上政务办理、进度查询、政策推送。"),
        order("ORD-2026-1011", "生产数据大屏", "数据可视化", "拓维制造", 128000, "completed", 55, provider2, 50, 20, "产线产量、设备开动率、质量指标实时看板。"),
        order("ORD-2026-1012", "生产报工系统", "Web 系统", "天工精密", 135000, "completed", 70, provider, 65, 28, "工单派发、扫码报工、计件工资核算。"),
        order("ORD-2026-1013", "能耗监测平台", "物联网", "新元能源", 160000, "completed", 90, provider2, 82, 35, "水电表远程抄表、能耗分析、超额预警。"),
        order("ORD-2026-1014", "员工培训小程序", "小程序开发", "华瑞建材", 56000, "completed", 60, provider, 55, 18, "课程学习、在线考试、培训档案。"),
    ]
    # 把其中一笔进行中的订单关联到“已匹配”的需求上，演示需求→订单的关联
    orders[6].demand_id = demands[3].id
    db.add_all(orders)
    db.flush()

    # ---------- 6. 成功案例 ----------
    cases = [
        Case(title="政务服务小程序", company="示范区管委会", category="政务", summary="把 30 余项高频政务事项搬到手机上，实现预约、办理、查询一站式服务。", result="上线 2 周注册用户破 2 万", tags="小程序,政务", created_at=now - timedelta(days=12)),
        Case(title="生产数据大屏", company="拓维制造", category="制造", summary="打通产线设备数据，产量、开动率、良品率实时上屏，管理层随时掌握生产状态。", result="3 个月上线，决策效率提升 35%", tags="数据大屏,制造", created_at=now - timedelta(days=20)),
        Case(title="企业官网与商城一体化", company="星辰科技有限公司", category="电商", summary="品牌官网与在线商城统一设计，支持产品展示、在线下单与客户留资。", result="首月线上询盘增长 48%", tags="官网,电商", created_at=now - timedelta(days=30)),
        Case(title="AI 智能质检系统", company="天工精密", category="AI", summary="基于视觉识别对零件外观进行自动检测，替代人工目检，降低漏检率。", result="人工质检成本下降 60%", tags="AI,质检", created_at=now - timedelta(days=40)),
        Case(title="智慧农业物联网平台", company="青禾农业", category="农业", summary="部署土壤、气象传感器与远程灌溉阀门，手机端即可查看与控制。", result="覆盖 300 亩试点基地，节水 25%", tags="物联网,农业", created_at=now - timedelta(days=50)),
        Case(title="供应链协同平台", company="汇通供应链", category="供应链", summary="上下游订单在线协同、库存共享与自动对账，减少人工沟通成本。", result="整体交付周期缩短 40%", tags="供应链,Web", created_at=now - timedelta(days=60)),
    ]
    db.add_all(cases)

    # ---------- 7. 首页业务流程 ----------
    steps = [
        ProcessStep(step_no=1, title="提交需求", description="需求方在线填写项目需求、预算与期望时间。"),
        ProcessStep(step_no=2, title="需求梳理", description="需求发布后 1 个工作日内完成梳理，明确范围与交付标准。"),
        ProcessStep(step_no=3, title="匹配开发者", description="从 OPC / FDE 开发者库中精准匹配合适人选。"),
        ProcessStep(step_no=4, title="确认合作", description="双方沟通方案、报价与排期，确认合作意向。"),
        ProcessStep(step_no=5, title="项目交付", description="按里程碑推进开发，交付进度全程可见。"),
        ProcessStep(step_no=6, title="验收结算", description="验收通过后完成结算，项目沉淀为成功案例。"),
    ]
    db.add_all(steps)

    db.commit()
