# DAYNOVA 极昼未来 · 开发者协同平台

面向「门户展示 / 需求方 / 接单方 / 系统管理员」四类角色的企业需求对接 · 开发者协同交付平台。
技术栈：**Vue 3 + Vite + Element Plus + Pinia + Vue Router + ECharts**（前端），**FastAPI + SQLAlchemy + SQLite**（后端）。
品牌名/公司名集中在 `frontend/src/config.js`，改一处全站生效。

## 一、四类角色能做什么

| 角色 | 演示账号 / 密码 | 入口 | 功能 |
|---|---|---|---|
| 门户展示 | `park` / `park123` | 首页 `/` | 看首页门户：总体数字（开发者/社群/订单/服务企业/交付金额）、**供需丰富度看板**（6 计数 + 认证环形/预算柱状/地域横条）、交付流程、项目案例 |
| 需求方 | `demander` / `demand123` | 需求中心 `/demand` | 提交需求（12 个类别，含 3 条 AI 业务条线）；**智能推荐候选人、选择意向交付人员**；查看「我的需求」跟进状态、备注、确认收货 |
| 接单方 | `provider` / `provider123` | 订单大厅 `/orders` | 浏览订单（可按状态筛选、关键词搜索）、接单、完成交付、查看详情；「我接的单」 |
| 系统管理员 | `admin` / `admin123` | 管理后台 `/admin` | **拥有全部菜单与接口权限**：运营后台（数据看板 + 7 天趋势 + **活跃度 8 指标与 6 月双折线**、需求跟进、订单管理、开发者与社群、意向待办），也能进需求中心和订单大厅；全平台数据统一在运营后台查看 |

> 系统管理员的超级权限由后端 `deps.py` 的 `SUPER_ADMIN` 常量统一控制（当前值 `admin`），改这一处即可调整。
>
> **菜单权限 ≠ 数据权限**：管理员能进入所有菜单，但「我的需求」「我接的单」按归属严格过滤——只显示管理员本人提交/接的（通常为空）；要看全平台需求/订单，去运营后台的「需求跟进」「订单管理」或订单大厅列表。
> 另外还准备了 `demander2 / demand123`、`provider2 / provider123` 两个备用账号，方便同时验证「别人不能完成我的订单」等权限规则。

### 注册账号

登录页点「立即注册」进入 `/register`，按身份二选一：

- **我要发布需求** → 注册为需求方（`demander`），登录后进需求中心
- **我要接单** → 注册为接单方（`provider`），登录后进订单大厅

注册成功即自动登录，无需二次操作。安全规则：

- 角色由后端 `auth.py` 的白名单 `REGISTERABLE_ROLES` 控制，**只接受 `demander` / `provider`**，外部无法注册成管理员或门户角色；
- 用户名唯一（重复返回 400），密码至少 6 位，加盐哈希后存储，不存明文；
- 确认密码需与密码一致（前端校验）。

## 二、目录结构

```
园区平台/
├── backend/                  # FastAPI 后端
│   ├── app/
│   │   ├── main.py           # 应用入口（建表 + 灌演示数据 + 路由注册）
│   │   ├── config.py         # 配置（数据库地址、JWT、CORS）
│   │   ├── database.py       # SQLAlchemy 引擎与会话
│   │   ├── models.py         # 8 张表的模型
│   │   ├── schemas.py        # 请求体校验
│   │   ├── security.py       # 密码哈希 + JWT
│   │   ├── deps.py           # 当前用户、角色权限依赖
│   │   ├── serializers.py    # 统一返回结构
│   │   ├── seed.py           # 演示数据
│   │   └── routers/          # auth / public / demands / orders / admin
│   ├── requirements.txt
│   ├── run.py                # python run.py 即可启动
│   └── smoke_test.py         # 57 项接口自测脚本（自包含，自动清理）
├── frontend/                 # Vue 3 前端
│   ├── src/
│   │   ├── api/http.js       # axios 实例（自动带 token、统一错误提示）
│   │   ├── stores/auth.js    # Pinia 登录状态
│   │   ├── router/index.js   # 路由 + 角色守卫
│   │   ├── layouts/MainLayout.vue
│   │   ├── views/            # Home / Login / Register / DemandSubmit / OrderHall / AdminDashboard
│   │   ├── utils/labels.js   # 角色、状态、金额格式化
│   │   ├── config.js         # 品牌名占位符，改这里就能全站换名
│   │   ├── components/       # BrandMark 扁平标记
│   │   └── styles/main.css   # 全站设计令牌与样式
│   ├── package.json
│   └── vite.config.js        # 开发代理 /api -> 127.0.0.1:8000
├── FDE平台demo.html          # 单文件离线演示（真实前端构建 + 内置 mock，数据已字母化脱敏）
├── 客户案例材料/             # 案例提交材料包（方案文档/流程 HTML/架构图/测试记录/权限方案/截图）
└── README.md
```

## 三、本地启动（两步）

前提：已安装 Python 3.10+ 和 Node.js 18+。

**第 1 步：启动后端**（开一个终端）

```bash
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

看到 `Uvicorn running on http://127.0.0.1:8000` 即成功。接口文档：http://127.0.0.1:8000/docs

**第 2 步：启动前端**（再开一个终端）

```bash
cd frontend
npm install
npm run dev
```

浏览器打开 **http://127.0.0.1:5173** 即可。登录页下方有演示账号，点一下自动填充。

## 四、常用操作

- **清空业务数据（当前状态）**：账号保留，需求/订单/案例/开发者/社群已清空，方便从零手动走流程。在 `backend` 目录执行：
  ```bash
  python -c "from app.database import SessionLocal; from app.models import Demand,Order,Case,Developer,Community; db=SessionLocal(); [db.query(m).delete() for m in [Order,Demand,Developer,Community,Case]]; db.commit(); print('cleared')"
  ```
  > 账号表 `users` 必须保留，否则重启后端会自动把全部演示数据灌回来。
- **恢复演示数据**：停掉后端，删除 `backend/data/park.db`，重新启动后端会自动重新灌入全部演示数据。
- **跑接口自测**：后端启动后，在 `backend` 目录执行 `python smoke_test.py`（57 项检查，脚本会自行清理测试数据，不污染库）。

### 状态机（订单与需求如何联动）

```
订单：待接单 open → 进行中 in_progress → 待验收 completed → 已验收 accepted
需求：待跟进 pending → 跟进中 following → 已匹配 matched → 已关闭 closed
```

- 需求提交 → 自动生成待接单订单（通过 `demand_id` 关联）
- 接单方完成交付 → 订单变 `completed`（前端显示"待验收"）
- **需求方在「需求中心 → 我的需求」点「确认收货」→ 订单变 `accepted`、关联需求自动变 `closed` 结案**
- 只有该需求的需求方能确认收货（系统管理员可代确认）；重复确认、非完成状态确认都会被拒绝。
- **构建前端**：`cd frontend && npm run build`，产物在 `frontend/dist`。

### 手动走一遍完整流程

1. 用 `demander` 登录 → 需求中心提交一条需求（**提交后订单大厅会自动生成一笔待接单订单**）。
2. 用 `admin` 登录 → 运营后台「需求跟进」给刚提交的需求改状态、写备注。
3. 切回 `demander` 刷新「我的需求」，能看到跟进状态和备注。
4. 用 `provider` 登录 → 订单大厅看到自动生成的订单，点「接单」→「完成交付」。
5. **切回 `demander` 刷新「我的需求」，订单显示「待验收」，点「确认收货」→ 订单变「已验收」、需求自动结案为「已关闭」。**
6. 用 `admin` 刷新运营后台，看板订单数、交付金额随之更新。

## 五、接口一览

| 方法 | 路径 | 权限 | 说明 |
|---|---|---|---|
| POST | `/api/auth/login` | 公开 | 登录，返回 token 和用户信息 |
| POST | `/api/auth/register` | 公开 | 注册（role 仅 demander/provider，返回 token 直接登录） |
| GET | `/api/auth/me` | 登录 | 当前用户 |
| GET | `/api/public/home` | 公开 | 首页：stats + process + cases + richness（供需丰富度 9 项） |
| POST | `/api/demands` | 需求方 / 管理员 | 提交需求（同时自动生成一笔待接单订单，两表通过 demand_id 关联） |
| GET | `/api/demands/mine` | 需求方 / 管理员 | 我的需求（严格按本人过滤，管理员也只看自己提交的；含跟进状态、备注、关联订单与已选意向人员） |
| GET | `/api/demands/{id}/recommended` | 需求方（本人） | 意向推荐名单：按需求类别匹配交付人员擅长领域，匹配者优先、其余兜底列出 |
| GET | `/api/demands/{id}/intents` | 需求方（本人） | 查看自己某条需求已选的意向人员 |
| POST | `/api/demands/{id}/intents` | 需求方（本人） | 提交/修改意向（provider_ids 列表，覆盖式保存，只能操作自己的需求） |
| GET | `/api/orders` | 接单方 / 管理员 | 订单列表，支持 status / keyword / only_mine |
| GET | `/api/orders/mine` | 接单方 / 管理员 | 我接的单（严格按本人过滤，管理员也只看自己接的） |
| POST | `/api/orders/{id}/take` | 接单方 / 管理员 | 接单 |
| POST | `/api/orders/{id}/complete` | 接单方 / 管理员 | 完成交付（只能操作自己的订单） |
| POST | `/api/orders/{id}/accept` | 需求方 / 管理员 | 确认收货（订单 completed→accepted，需求自动 closed；只能确认自己需求的订单） |
| GET | `/api/admin/dashboard` | 运营 / 管理员 | 数据看板统计 + 7 天趋势 + activity（活跃度 8 指标 + 6 月双序列） |
| GET | `/api/admin/demands` | 运营 / 管理员 | 需求列表 |
| PATCH | `/api/admin/demands/{id}` | 运营 / 管理员 | 跟进需求（状态 + 备注） |
| GET | `/api/admin/orders` | 运营 / 管理员 | 订单列表 |
| PATCH | `/api/admin/orders/{id}` | 运营 / 管理员 | 修改订单状态 |
| GET | `/api/admin/ecosystem` | 运营 / 管理员 | 社群与 OPC/FDE 开发者列表 |
| GET | `/api/admin/intents` | 运营 / 管理员 | 意向待办：全平台需求方选择的意向交付人员，按时间倒序 |

> 「管理员」即 `admin` 系统管理员，由后端 `require_roles` 统一放行，可访问上表所有接口。

## 六、从 SQLite 切换到 MySQL

代码里用的是 SQLAlchemy ORM，业务代码不写死方言。切换只需三步：

1. 安装驱动：`python -m pip install pymysql`
2. 在 MySQL 建库：`CREATE DATABASE park_platform DEFAULT CHARSET utf8mb4;`
3. 用环境变量启动后端：

```bash
# Git Bash / macOS / Linux
DATABASE_URL=mysql+pymysql://root:你的密码@127.0.0.1:3306/park_platform python -m uvicorn app.main:app --port 8000

# Windows PowerShell
$env:DATABASE_URL="mysql+pymysql://root:你的密码@127.0.0.1:3306/park_platform"; python -m uvicorn app.main:app --port 8000
```

启动时会自动建表并灌演示数据。

## 七、关于 OPC / FDE 的口径

当前演示数据按以下口径统计，如果你们团队定义不同，改 `backend/app/seed.py` 里的文案即可：

- **OPC**：独立开发者 / 一人公司
- **FDE**：前沿部署工程师

## 八、上线前必须改的安全项

当前是本地演示配置，正式部署前请：

- 设置环境变量 `JWT_SECRET` 为随机强密钥（不要用代码里的默认值）
- 把 `CORS_ORIGINS` 改成正式前端域名
- 数据库换 MySQL 并设置强密码；不要提交 `data/*.db` 到仓库
- 用 Nginx 托管前端构建产物并反向代理 `/api`，后端用 `--workers` 或多个进程跑
- 登录接口增加限流，演示账号密码全部替换

## 九、视觉重构说明

前端按 [unslop](https://github.com/heydamir/unslop) 的设计审计方法重构过一轮：先列出问题，再定方向，最后依次修间距、颜色、图标、文案、字体、布局、细节、视觉和动效。原作者 Damir Sokolovsky（[@heydamir](https://x.com/heydamir)），CC BY 4.0。

设计方向是「部署蓝图（Deployment Blueprint）」：冷白纸面 `#f2f5f6` + 蓝图靛 `#1e4e6b` 承担结构与主操作，朱红验收章 `#c4452d` 是全站唯一高饱和信号色（克制使用）；衬线标题 + 无衬线正文 + 等宽数字三级字体体系；方形状态章贯穿订单、需求和看板；后台主图保持"一张大图"的克制原则。

- **换品牌名**：只改 `frontend/src/config.js` 的 `BRAND_NAME` / `BRAND_CN` / `BRAND_TAGLINE` / `COMPANY_NAME`，导航、页脚、登录页和浏览器标题会自动更新。
- **中文字体**：正文 `@fontsource/noto-sans-sc`（400/500/600）、标题 `@fontsource/noto-serif-sc`（700），全部本地加载真实字重，不依赖访客电脑装了什么字体。
- **想恢复演示数据**：停后端删 `backend/data/park.db` 再启动，页面上的统计和案例会一起回到初始状态。

## 十、单文件离线演示（FDE平台demo.html）

根目录 `FDE平台demo.html`（约 2.7MB）是**真实前端的构建产物**内联成单个 HTML，并注入了一套模拟后端，双击即可离线运行，适合外发演示：

- 界面、组件、交互与真实系统 1:1（同一份源码构建，非手工仿制）；数据来自真实库导出。
- 登录保留（hash 路由 + 内置 mock 接口），四个演示账号可切换角色走通「提交需求 → 推荐候选人 → 派单 → 接单 → 完成 → 确认收货」全流程。
- **已整体脱敏**：品牌/公司名替换为 DEMO/演示平台/某科技服务有限公司；数据内企业名为 A公司~M公司、人名为 A/B/C 字母代号，拼音用户名、微信号、邮箱均已重置。
- 重新生成需重跑构建流程：临时切 hash 路由 + 去 CJK 字体 import → `vite build`（单 chunk）→ 导出 SQLite → 内联 CSS/JS + 注入 mock 与数据 → 还原源码。构建后务必重跑脱敏脚本，两份副本（根目录 + 客户案例材料/06）保持同步。
