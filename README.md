# 医疗HIS系统测试管理平台（Python后端）

> 基于 **FastAPI + SQLAlchemy + SQLite** 构建的医疗HIS系统测试管理平台后端服务，实现RBAC角色权限管理、业务流程库、测试用例、测试数据、测试任务、执行记录、报告统计等核心模块。

---

## 技术栈

| 技术 | 版本 | 说明 |
|-----|------|------|
| Python | 3.10+ | 运行环境 |
| FastAPI | 0.111 | Web框架，自动生成Swagger文档 |
| Uvicorn | 0.30 | ASGI服务器 |
| SQLAlchemy | 2.0 | ORM框架 |
| Pydantic | 2.7 | 数据校验与序列化 |
| python-jose | 3.3 | JWT令牌生成与校验 |
| passlib | 1.7 | 密码哈希（BCrypt） |
| pandas | 2.2 | 数据导出Excel/CSV |
| openpyxl | 3.1 | Excel文件引擎 |
| pytest | 8.x | 单元测试框架 |
| httpx | 0.27 | 测试HTTP客户端 |

---

## 项目结构

```
his_test_platform/
├── main.py                 # FastAPI应用入口
├── config.py               # 全局配置（JWT密钥、数据库路径等）
├── database.py             # SQLAlchemy引擎、Session、Base基类
├── models.py               # 数据库ORM模型（15张表）
├── auth.py                 # JWT工具 + BCrypt密码处理
├── dependencies.py         # 依赖注入（当前用户、权限校验、数据范围隔离）
├── init_db.py              # 数据库初始化脚本（预置角色/菜单/管理员）
├── requirements.txt        # Python依赖清单
├── .env.example            # 环境变量配置示例
├── README.md               # 本文档
│
├── schemas/                # Pydantic数据模型（请求/响应校验）
│   ├── common.py           # 通用响应、分页参数
│   ├── auth.py             # 登录、用户、角色、菜单
│   ├── process.py          # 业务流程、节点
│   ├── test.py             # 用例、数据、任务、执行、报告
│   └── statistics.py       # 统计看板
│
├── routers/                # API路由（按模块划分）
│   ├── auth.py             # 认证接口（登录/刷新/用户信息/登出）
│   ├── users.py            # 用户CRUD + 角色分配
│   ├── roles.py            # 角色管理 + 菜单权限分配
│   ├── processes.py        # 业务流程库（CRUD + 发布 + 节点维护）
│   ├── test_cases.py       # 测试用例（CRUD + 分页 + 绑定流程）
│   ├── test_data.py        # 测试数据（CRUD + 占用/释放 + Excel导出）
│   ├── test_tasks.py       # 测试任务（创建/分配/状态流转）
│   ├── executions.py       # 执行记录（提交结果 + 查询）
│   ├── reports.py          # 测试报告（生成/发布/查询）
│   └── statistics.py       # 统计看板（Dashboard + CSV导出）
│
└── tests/                  # 单元测试
    ├── conftest.py         # pytest fixtures（内存数据库、客户端、Token）
    ├── test_auth.py        # 认证模块测试
    ├── test_processes.py   # 流程模块测试
    └── test_test_cases.py  # 用例模块测试
```

---

## 快速开始

### 1. 安装依赖

```bash
cd his_test_platform
pip install -r requirements.txt
```

### 2. 配置环境变量（可选）

```bash
cp .env.example .env
# 按需修改 .env 中的 JWT密钥、数据库路径等
```

### 3. 初始化数据库

```bash
python init_db.py
```

> 该脚本会：
> - 创建所有数据表
> - 预置科室数据（门诊部、住院部、药房、医技科室等）
> - 预置5个系统角色（SYS_ADMIN / MEDICAL_TESTER / DEPT_COLLABORATOR / TEST_LEAD / OBSERVER）
> - 预置菜单权限及角色-菜单关联
> - 创建管理员账号 **admin / Admin@123**

### 4. 启动服务

```bash
python main.py
```

服务默认运行在：`http://localhost:8000`

- API 文档（Swagger UI）：`http://localhost:8000/docs`
- 健康检查：`http://localhost:8000/actuator/health`

---

## 核心功能模块

### 1. 用户与RBAC角色权限管理

- **用户管理**：基于角色的访问控制，支持多科室归属
- **角色定义**：
  - `SYS_ADMIN`：系统管理员（全部权限）
  - `MEDICAL_TESTER`：医疗业务测试工程师（流程/用例/数据/执行/报告）
  - `DEPT_COLLABORATOR`：科室协作人员（仅本科室数据与任务）
  - `TEST_LEAD`：测试Lead（全局统计、任务调度、报告审核）
  - `OBSERVER`：只读观察员（仅看板与报告）
- **菜单权限**：目录/菜单/按钮三级权限，后端动态返回菜单树
- **数据权限**：按`dept_id`科室隔离，支持"全部/本部门/本部门及子部门/仅本人"四种数据范围

### 2. 业务流程库管理

- 维护HIS四大核心流程：门诊流程、住院流程、药房流程、医技流程
- 流程节点结构化存储（开始/任务/判断/结束），支持正常分支与异常分支JSON
- 流程版本管理：已发布流程不可直接修改，需创建新版本
- 流程图JSON存储，供前端渲染

### 3. 测试用例管理

- 用例与流程节点绑定，覆盖正常/异常分支
- 优先级：P0/P1/P2/P3
- 测试类型：功能/接口/UI/贯通
- 状态流转：草稿 → 评审中 → 已发布 → 已废弃

### 4. 测试数据管理

- 五类数据：患者、医生、药品、检查项目、收费项目
- 按科室隔离，支持占用/释放机制（防止测试数据冲突）
- 支持Excel导出（pandas + openpyxl）

### 5. 测试任务管理

- 按测试计划拆分任务，分配到具体科室与执行人
- 状态流转：待执行 → 执行中 → 通过/失败/阻塞/跳过
- 支持前置任务依赖（贯通测试场景）

### 6. 测试执行记录

- 按流程节点记录实际结果、截图、日志
- 自动关联缺陷ID
- 支持批量查询与分页

### 7. 测试报告与统计

- 报告类型：计划执行、流程覆盖、费用准确、贯通测试、综合质量
- 统计看板：KPI卡片、执行趋势、科室分布、覆盖率雷达图、缺陷分布
- 支持CSV导出

---

## 接口规范

### 认证方式

所有业务接口需在请求头中携带 JWT Access Token：

```http
Authorization: Bearer <access_token>
```

### 通用响应格式

```json
{
  "code": 200,
  "message": "success",
  "data": { }
}
```

### 核心接口一览

| 模块 | 基础路径 | 关键接口 |
|-----|---------|---------|
| 认证 | `/api/v1/auth` | POST `/login`、POST `/refresh`、GET `/info`、POST `/logout` |
| 用户 | `/api/v1/users` | GET `/`、POST `/`、PUT `/{id}`、DELETE `/{id}`、POST `/{uid}/roles/{rid}` |
| 角色 | `/api/v1/roles` | GET `/`、POST `/`、PUT `/{id}`、POST `/{id}/menus` |
| 流程 | `/api/v1/processes` | GET `/`、POST `/`、PUT `/{id}`、PUT `/{id}/publish`、DELETE `/{id}` |
| 用例 | `/api/v1/test-cases` | GET `/`、POST `/`、PUT `/{id}`、DELETE `/{id}` |
| 数据 | `/api/v1/test-data` | GET `/`、POST `/`、PUT `/{id}`、PUT `/{id}/occupy`、PUT `/{id}/release`、GET `/export/excel` |
| 任务 | `/api/v1/test-tasks` | GET `/`、POST `/`、PUT `/{id}/assign/{uid}`、PUT `/{id}/status/{status}` |
| 执行 | `/api/v1/executions` | GET `/`、POST `/` |
| 报告 | `/api/v1/reports` | GET `/`、POST `/`、PUT `/{id}/publish` |
| 统计 | `/api/v1/statistics` | GET `/dashboard`、GET `/export/csv` |

---

## 数据库设计

使用 **SQLite** 本地文件数据库，无需单独安装数据库服务。共15张核心表：

| 表名 | 说明 |
|-----|------|
| `sys_department` | 科室组织架构 |
| `sys_user` | 系统用户 |
| `sys_role` | 角色定义（含数据范围） |
| `sys_menu` | 菜单权限 |
| `sys_user_role` | 用户-角色关联 |
| `sys_role_menu` | 角色-菜单关联 |
| `biz_process_def` | 业务流程定义 |
| `biz_process_node` | 流程节点 |
| `test_case` | 测试用例 |
| `test_data` | 测试数据集 |
| `test_plan` | 测试计划 |
| `test_task` | 测试任务 |
| `test_execution_log` | 测试执行记录 |
| `test_report` | 测试报告 |
| `sys_audit_log` | 审计日志 |

---

## 运行测试

```bash
# 安装测试依赖
pip install pytest httpx

# 运行全部测试
pytest tests/ -v

# 运行指定模块
pytest tests/test_auth.py -v
pytest tests/test_processes.py -v
pytest tests/test_test_cases.py -v
```

测试特点：
- 使用 **内存SQLite数据库**（`:memory:`），不污染本地数据文件
- 自动初始化表结构与基础数据（科室、角色、管理员）
- 每个测试用例独立事务，测试结束后自动回滚
- 提供 `admin_headers` fixture，自动完成管理员登录并注入Token

---

## 配置说明

复制 `.env.example` 为 `.env`，可自定义以下参数：

| 配置项 | 默认值 | 说明 |
|-------|-------|------|
| `SECRET_KEY` | 内置默认值 | JWT签名密钥，生产环境请务必修改 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 30 | Access Token有效期（分钟） |
| `REFRESH_TOKEN_EXPIRE_MINUTES` | 10080 | Refresh Token有效期（分钟，7天） |
| `SQLITE_DB_PATH` | `./his_test_platform.db` | SQLite数据库文件路径 |

---

## 安全说明

- 用户密码使用 **BCrypt** 哈希存储，数据库中无明文密码
- JWT Access Token 有效期30分钟，Refresh Token 有效期7天
- 所有业务接口默认需携带有效Token，匿名仅可访问登录/健康检查
- 后端接口使用 `@PreAuthorize` 风格的权限校验（基于 `permission` 字符串）
- 数据查询自动附加科室范围过滤，防止越权访问

---

## 扩展建议

| 扩展方向 | 实现思路 |
|---------|---------|
| **贯通测试自动化** | 在 `test_tasks` 中增加 `pre_task_id` 联动，前置任务通过后自动解锁后续任务 |
| **费用核对引擎** | 新增 `fee_reconciliation` 表，通过只读视图读取HIS测试环境收费数据进行比对 |
| **消息通知** | 集成Celery + Redis，实现任务分配/超时催办的异步消息推送 |
| **操作审计** | 利用FastAPI中间件拦截请求，写入 `sys_audit_log` |
| **数据迁移** | 使用Alembic管理数据库版本，支持从SQLite平滑迁移至MySQL/PostgreSQL |

---

## 许可证

内部项目，未经授权禁止外传。

---

> **文档版本**：V1.0  
> **关联文档**：《01-PRD文档》、《02-技术方案文档》
