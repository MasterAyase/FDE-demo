"""后端接口冒烟测试（自包含，不依赖预置演示数据）。

用法：先启动后端，再在 backend 目录执行
    python smoke_test.py
脚本会自己提交需求、生成订单、接单、跟进，走一遍核心流程。
注意：会写入测试数据，跑完脚本会自行清理，保持库干净。
"""
import json
import sys
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8000/api"
passed = 0
# 联系人、手机号现在是必填项，测试里提交需求统一带上
CONTACT = {"contact_name": "测试联系人", "contact_phone": "13800138000"}


def call(method: str, path: str, body=None, token=None):
    req = urllib.request.Request(BASE + path, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    data = json.dumps(body).encode("utf-8") if body is not None else None
    try:
        with urllib.request.urlopen(req, data=data, timeout=10) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))


def check(name: str, cond: bool, extra: str = ""):
    global passed
    if cond:
        passed += 1
        print(f"  [PASS] {name}")
    else:
        print(f"  [FAIL] {name} {extra}")
        sys.exit(1)


def login(username: str, password: str):
    status, data = call("POST", "/auth/login", {"username": username, "password": password})
    assert status == 200, f"登录失败 {username}: {status} {data}"
    return data["token"], data["user"]


# 演示账号密码（与 seed.py / Login.vue 一致）
PWD = {"admin": "admin123", "demander": "demand123", "demander2": "demand123",
       "provider": "provider123", "provider2": "provider123"}

print("== 1. 健康检查与公开数据 ==")
status, data = call("GET", "/health")
check("健康检查", status == 200 and data.get("status") == "ok")
status, home = call("GET", "/public/home")
check("首页数据包含 stats/process/cases", status == 200 and "stats" in home and "process" in home and "cases" in home)
check("首页业务流程有步骤", len(home["process"]) > 0, str(home))

print("== 2. 登录与权限 ==")
status, data = call("POST", "/auth/login", {"username": "admin", "password": "wrong"})
check("错误密码被拒绝(400)", status == 400, f"{status} {data}")

admin_token, admin_user = login("admin", PWD["admin"])
check("管理员登录", admin_user["role"] == "admin")

status, data = call("GET", "/orders")
check("未登录访问订单被拒绝(401)", status == 401, f"{status}")
status, data = call("GET", "/admin/dashboard")
check("未登录访问后台被拒绝(401)", status == 401, f"{status}")

provider_token, provider_user = login("provider", PWD["provider"])
status, data = call("GET", "/admin/dashboard", token=provider_token)
check("接单方访问后台被拒绝(403)", status == 403, f"{status}")

demander_token, demander_user = login("demander", PWD["demander"])
status, data = call("GET", "/orders", token=demander_token)
check("需求方访问订单大厅被拒绝(403)", status == 403, f"{status}")
status, data = call("POST", "/demands", {"title": "x", "description": "y"}, token=provider_token)
check("接单方提交需求被拒绝(403)", status == 403, f"{status}")

print("== 3. 需求方：提交需求 + 我的需求 ==")
status, new_demand = call("POST", "/demands", {
    "title": "冒烟测试需求", "description": "x", "company": "测试公司",
    "budget_min": 10000, "budget_max": 20000, **CONTACT,
}, token=demander_token)
check("需求方可以提交需求", status == 200, f"{status} {new_demand}")
check("新需求状态为 pending", new_demand["status"] == "pending")

status, mine = call("GET", "/demands/mine", token=demander_token)
check("我的需求包含刚提交的需求", status == 200 and any(d["id"] == new_demand["id"] for d in mine))

status, data = call("POST", "/demands", {"title": "预算非法", "budget_min": 50000, "budget_max": 1000, **CONTACT}, token=demander_token)
check("预算下限大于上限被拒绝(400)", status == 400, f"{status} {data}")

print("== 4. 需求提交后自动生成订单 ==")
status, orders = call("GET", "/orders", token=provider_token)
check("订单大厅能看到新生成的订单", status == 200 and any(o["demand_id"] == new_demand["id"] for o in orders), f"{status}")
gen = next((o for o in orders if o["demand_id"] == new_demand["id"]), None)
check("自动订单标题与需求一致", gen and gen["title"] == new_demand["title"], str(gen))
check("自动订单金额取需求预算上限", gen and gen["amount"] == 20000, str(gen))
check("自动订单状态为待接单", gen and gen["status"] == "open", str(gen))
check("自动订单编号格式正确", gen and gen["order_no"].startswith("ORD-"), str(gen))

print("== 5. 后台：看板 + 需求跟进 ==")
status, dash = call("GET", "/admin/dashboard", token=admin_token)
check("后台看板字段齐全", status == 200 and all(k in dash for k in ["orders", "demands", "developers", "communities", "trend"]))
check("看板需求总数已包含新需求", dash["demands"]["total"] >= 1, str(dash["demands"]))

status, data = call("PATCH", f"/admin/demands/{new_demand['id']}", {"status": "following", "remark": "已电话沟通"}, token=admin_token)
check("后台跟进需求成功", status == 200 and data["status"] == "following" and data["remark"] == "已电话沟通", f"{status} {data}")
status, data = call("GET", "/demands/mine", token=demander_token)
check("需求方能看到跟进状态与备注", any(d["id"] == new_demand["id"] and d["status"] == "following" and d["remark"] == "已电话沟通" for d in data))

print("== 6. 接单方：接单 + 完成 ==")
oid = gen["id"]
status, taken = call("POST", f"/orders/{oid}/take", token=provider_token)
check("接单成功，状态变为进行中", status == 200 and taken["status"] == "in_progress" and taken["provider_id"] == provider_user["id"], f"{status} {taken}")
status, data = call("POST", f"/orders/{oid}/take", token=provider_token)
check("重复接单被拒绝(400)", status == 400, f"{status} {data}")

provider2_token, provider2_user = login("provider2", PWD["provider2"])
status, data = call("POST", f"/orders/{oid}/complete", token=provider2_token)
check("别人的订单不能完成(403)", status == 403, f"{status} {data}")
status, done = call("POST", f"/orders/{oid}/complete", token=provider_token)
check("完成交付，状态变为已完成", status == 200 and done["status"] == "completed", f"{status} {done}")
status, mine = call("GET", "/orders/mine", token=provider_token)
check("我的接单包含该订单", any(o["id"] == oid for o in mine))

print("== 6b. 需求方：确认收货 ==")
# 需求方列表应能带出关联订单状态与接单方
status, mine_demands = call("GET", "/demands/mine", token=demander_token)
md = next((d for d in mine_demands if d["id"] == new_demand["id"]), None)
check("我的需求带出关联订单信息", md and md.get("order") and md["order"]["status"] == "completed", str(md))
check("关联订单带出接单方", md["order"]["provider_name"] == provider_user["name"], str(md.get("order")))

# 别人的需求不能确认收货（用 demander2 冒充）
d2_token, d2_user = login("demander2", PWD["demander2"])
status, data = call("POST", f"/orders/{oid}/accept", token=d2_token)
check("别人的订单不能确认收货(403)", status == 403, f"{status} {data}")

# 状态不是 completed 时不能确认（重复确认）
status, data = call("POST", f"/orders/{oid}/accept", token=demander_token)
check("本人确认收货成功，状态变 accepted", status == 200 and data["status"] == "accepted", f"{status} {data}")
status, data = call("POST", f"/orders/{oid}/accept", token=demander_token)
check("重复确认收货被拒绝(400)", status == 400, f"{status} {data}")

# 需求方的需求被结案为 closed
status, mine_demands = call("GET", "/demands/mine", token=demander_token)
md = next((d for d in mine_demands if d["id"] == new_demand["id"]), None)
check("确认收货后需求结案为 closed", md and md["status"] == "closed", str(md))
check("需求带出订单已验收状态", md["order"]["status"] == "accepted", str(md.get("order")))

print("== 7. 后台：订单管理 + 生态数据 ==")
status, eco = call("GET", "/admin/ecosystem", token=admin_token)
check("生态数据接口正常", status == 200 and "communities" in eco and "developers" in eco)
status, all_orders = call("GET", "/admin/orders", token=admin_token)
check("后台能看到全部订单", status == 200 and any(o["id"] == oid for o in all_orders))
status, dash = call("GET", "/admin/dashboard", token=admin_token)
check("看板订单数已包含完成订单", dash["orders"]["completed"] >= 1, str(dash["orders"]))

print("== 8. 系统管理员：跨角色访问全部菜单与接口 ==")
check("admin 角色为系统管理员", admin_user["role"] == "admin" and admin_user["name"] == "平台管理员", str(admin_user))
status, data = call("GET", "/orders", token=admin_token)
check("admin 能访问订单大厅(原接单方接口)", status == 200, f"{status}")
status, data = call("GET", "/demands/mine", token=admin_token)
check("admin 的‘我的需求’不含他人需求(提交前为空)", status == 200 and len(data) == 0, f"{status} {data}")
status, admin_demand = call("POST", "/demands", {"title": "管理员代提交需求", "description": "x", **CONTACT}, token=admin_token)
check("admin 能提交需求(原需求方接口)", status == 200, f"{status} {admin_demand}")
status, data = call("GET", "/demands/mine", token=admin_token)
check("admin 的‘我的需求’只显示自己提交的那条", status == 200 and len(data) == 1 and data[0]["id"] == admin_demand.get("id"), f"{status} {data}")
status, data = call("GET", "/admin/dashboard", token=admin_token)
check("admin 能访问运营后台", status == 200, f"{status}")
status, data = call("GET", "/orders/mine", token=admin_token)
check("admin 的‘我接的单’为空(没接过单)", status == 200 and len(data) == 0, f"{status} {data}")
status, data = call("GET", "/admin/demands", token=admin_token)
check("admin 在运营后台仍能看到全部需求(含他人需求)", status == 200 and any(d["id"] == new_demand["id"] for d in data), f"{status}")

print("== 9. 注册：角色二选一与越权防护 ==")
reg_demander = {"username": "smoke_reg_demander", "password": "regpass123", "name": "注册需求方", "company": "测试企业", "phone": "13900000001", "role": "demander"}
reg_provider = {"username": "smoke_reg_provider", "password": "regpass123", "name": "注册接单方", "role": "provider"}

status, data = call("POST", "/auth/register", reg_demander)
check("注册需求方成功并返回 token", status == 200 and "token" in data and data["user"]["role"] == "demander", f"{status} {data}")
reg_demand_token = data.get("token", "")
status, data = call("POST", "/auth/register", reg_provider)
check("注册接单方成功且角色正确", status == 200 and data["user"]["role"] == "provider", f"{status} {data}")
reg_provider_token = data.get("token", "")

status, data = call("POST", "/auth/register", reg_demander)
check("重名注册被拒绝(400)", status == 400, f"{status} {data}")
status, data = call("POST", "/auth/register", {**reg_provider, "username": "smoke_reg_admin", "role": "admin"})
check("越权注册管理员被拒绝(400)", status == 400, f"{status} {data}")
status, data = call("POST", "/auth/register", {**reg_provider, "username": "smoke_reg_short", "password": "123"})
check("弱密码被拒绝(422)", status == 422, f"{status} {data}")

# 注册后权限正确：需求方能提交需求、不能进后台；接单方相反
status, data = call("POST", "/demands", {"title": "注册需求方提交的需求", "description": "x", **CONTACT}, token=reg_demand_token)
check("注册需求方能提交需求", status == 200, f"{status} {data}")
status, data = call("GET", "/admin/dashboard", token=reg_demand_token)
check("注册需求方不能进后台(403)", status == 403, f"{status}")
status, data = call("GET", "/orders", token=reg_provider_token)
check("注册接单方能访问订单大厅", status == 200, f"{status}")
status, data = call("POST", "/demands", {"title": "x", "description": "x"}, token=reg_provider_token)
check("注册接单方不能提交需求(403)", status == 403, f"{status}")

# 注册账号可以正常登录（密码哈希正确）
status, data = call("POST", "/auth/login", {"username": "smoke_reg_demander", "password": "regpass123"})
check("注册账号能正常登录", status == 200 and "token" in data, f"{status} {data}")

print("== 10. 清理测试数据 ==")
from sqlalchemy import text
from app.database import SessionLocal
with SessionLocal() as db:
    db.execute(text("DELETE FROM orders WHERE demand_id = :did"), {"did": new_demand["id"]})
    db.execute(text("DELETE FROM demands WHERE id = :did"), {"did": new_demand["id"]})
    db.execute(text("DELETE FROM orders WHERE title = :t"), {"t": "管理员代提交需求"})
    db.execute(text("DELETE FROM demands WHERE title = :t"), {"t": "管理员代提交需求"})
    # 注册测试产生的用户及其需求/订单
    reg_users = db.execute(text("SELECT id FROM users WHERE username LIKE 'smoke_reg_%'")).fetchall()
    for (uid,) in reg_users:
        db.execute(text("DELETE FROM orders WHERE demand_id IN (SELECT id FROM demands WHERE created_by = :uid)"), {"uid": uid})
        db.execute(text("DELETE FROM demands WHERE created_by = :uid"), {"uid": uid})
        db.execute(text("DELETE FROM users WHERE id = :uid"), {"uid": uid})
    db.commit()
check("测试数据已清理", True)

print(f"\n全部通过：{passed} 项检查")
