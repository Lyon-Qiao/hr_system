# 智联人事管理系统

基于 **FastAPI + SQLAlchemy + MySQL** 的人事后端，覆盖员工、角色、部门、薪资、考勤与报表六个模块，共 **30 个接口**，并附带一个由后端直接托管的管理页面（`/ui`，原生 HTML/CSS/JS，无需 Node）。

## 快速开始

**1. 准备环境**（Python 3.10+，建议单独虚拟环境）

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**2. 配置数据库**

```powershell
copy .env.sample .env
```

编辑 `.env`，填入 `DB_HOST` / `DB_PORT` / `DB_NAME` / `DB_USER` / `DB_PASSWORD`。

**3. 启动**

```powershell
.\.venv\Scripts\python.exe main.py
```

首次启动会自动检查并创建缺失的数据表。也可以用 `sql/init.sql` 手工建库。

| 入口 | 地址 |
|---|---|
| 管理页面 | http://localhost:8005/ |
| 接口文档 | http://localhost:8005/docs |

## 目录结构

```
HR_system/
├── api/            接口层（路由、参数校验、统一响应）
│   ├── response.py       统一响应 ok / fail / server_error
│   ├── attendances_api.py
│   ├── reports_api.py
│   ├── user_api.py       （薪资）
│   ├── employee_management.py
│   ├── role_api.py
│   └── dept_api.py
├── Dao/            数据访问层（SQLAlchemy 查询与事务）
├── model/          ORM 模型（5 张表）
├── schema/         Pydantic 请求模型
├── ui/             前端页面（index.html / style.css / app.js）
├── sql/            init.sql 建表、seed.sql 测试数据
├── scripts/        工具脚本（gen_er.py 生成 ER 图）
├── docs/           交付文档与 ER 图
├── database.py     数据库连接与会话
├── enums.py        考勤状态枚举
└── main.py         应用入口、路由注册、异常处理、静态托管
```

## 模块与接口

| 模块 | 路径前缀 | 接口数 |
|---|---|---|
| 员工管理 | `/api/v1/employees` | 5 |
| 角色管理 | `/api/v1/roles` | 5 |
| 部门管理 | `/api/v1/departments` | 5 |
| 薪资管理 | `/api/v1/salaries` | 5 |
| 考勤管理 | `/api/v1/attendance-records` | 5 |
| 报表与看板 | `/api/v1/reports` | 5 |

所有接口统一返回 `{code, message, data}`：`2000` 成功、`4004` 不存在、`4009` 冲突、`4222` 参数非法、`5000` 服务器错误。

## 数据库关系

![ER 关系图](docs/er-diagram.png)

## 文档

- [交付文档（源码 / 数据库 / 接口 / 开发手册 / 演示稿）](docs/交付文档.md)
- 建表脚本：[sql/init.sql](sql/init.sql)
- 测试数据：[sql/seed.sql](sql/seed.sql)

## 团队协作

`main` 已开启分支保护：所有改动走 `feature/xxx` 分支 → Pull Request → 至少 1 人 Approve → 合并。`.env` 已在 `.gitignore` 中，禁止提交。
