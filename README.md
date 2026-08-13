# AI 面试训练系统

> AI 扮演「面试官」而非「出题机」：动态出题 → 用户作答 → **AI 动态追问**（附折叠参考答案）→ **结构化评分**（分数/等级/优点/缺漏/改进建议，分字段落库）→ 整场报告 + **能力雷达**，全程落库支持历史回放与错题复盘。

## 项目介绍

本项目是一个**基于大模型的 AI 面试训练系统**，通过 OpenAI 兼容的 Tool Calling 能力，让 AI 模拟真实面试官对用户进行多轮动态追问与结构化评分，帮助求职者系统性地提升面试表现。

### 核心流程

1. **动态出题**：根据岗位、技术方向、难度动态生成/抽取面试题
2. **用户作答**：用户在训练页完成答题
3. **AI 动态追问**：AI 针对作答内容进行追问，参考答案默认折叠
4. **结构化评分**：AI 按 知识 / 深度 / 表达 / 逻辑 / 拓展 五个维度评分，产出分数、等级、优点、缺漏、改进建议
5. **整场报告**：训练结束后生成总结报告 + 能力雷达图
6. **数据沉淀**：会话、消息、评分、错题全程落库，支持历史回放与错题复盘

### 功能特性

**用户端**
- 注册 / 登录 / 个人信息 / 修改密码
- 训练首页：选岗位 + 技术方向 + 难度 + 题数，开始训练
- 训练页：答题 → AI 动态追问（参考答案默认折叠）→ 追问作答 → AI 结构化评分卡片
- 整场训练总结报告 + 能力雷达图
- 错题收藏与复盘打卡
- 训练历史与逐题回放
- AI 学习建议（自动生成学习计划）

**管理端**
- 用户管理（增改/启停/重置密码）
- 岗位与技术方向管理
- 面试题库管理（多条件筛选 + **AI 辅助出题**草稿确认）
- AI 模型配置（多模型，OpenAI 兼容）+ **连通性测试**
- Prompt 模板管理（6 大场景，同场景互斥启用）
- AI 调用日志（Token/耗时/成功率/趋势/按模型）+ 工具调用日志

### 创新点

1. **AI 面试官链路**：出题→追问→评分→缺漏→参考答案，动态闭环
2. **Tool Calling 落地**：手工组装 tools JSON，`tool_registry` 分发（`query_question_bank` / `save_learning_plan`）
3. **结构化评分**：强制 JSON 输出 + Pydantic 校验 + 带错重问
4. **训练可沉淀**：快照式存储，会话/消息/评分/错题全落库，支持回放
5. **双日志**：`ai_call_log`（token/耗时/成功率）+ `tool_call_log`，管理端统计图表

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Python 3.14 · FastAPI · SQLAlchemy 2.0 (async) · Alembic · PyJWT · bcrypt |
| 前端 | Vue3 · Vite · Element-Plus · Vue-Router · Pinia · Axios · ECharts |
| AI | OpenAI 兼容 SDK（默认 DeepSeek），Tool Calling / JSON 结构化输出 |
| 数据库 | MySQL 8 |

## 环境要求

| 组件 | 版本要求 | 说明 |
|---|---|---|
| Python | ≥ 3.11 | 建议 3.14 |
| Node.js | ≥ 18 | 前端构建 |
| npm | ≥ 9 | 随 Node 安装 |
| MySQL | 8.x | 需支持 utf8mb4 |
| DeepSeek API Key | 任意版本 | 或其他 OpenAI 兼容服务 |

## 快速开始

### 1. 准备环境

```bash
# 克隆项目
git clone https://github.com/huxiaoxiao03/AI-Interview-Assistant.git
cd AI-Interview-Assistant

# 复制后端环境变量文件并填写数据库账号密码
cp backend/.env.example backend/.env
# 编辑 backend/.env：修改 DB_USER / DB_PASSWORD 等
```

### 2. 初始化并启动后端

```bash
cd backend
# 建议创建虚拟环境
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux / macOS

pip install -r requirements.txt

python scripts/init_db.py       # 建库 + alembic 迁移
python scripts/seed.py          # 初始化管理员/演示岗位/默认模型/默认 Prompt
python -m uvicorn app.main:app --port 8000 --reload
```

启动后访问：
- 接口文档（Swagger）：http://127.0.0.1:8000/docs
- 健康检查：http://127.0.0.1:8000/health

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

访问 http://127.0.0.1:5173

> Vite 开发服务器已将 `/api` 代理到 `http://127.0.0.1:8000`（见 `frontend/vite.config.js`）。

### 4. 配置 AI 模型（DeepSeek）

1. 使用种子账号登录管理端：`admin / admin123`
2. 进入「模型配置」，编辑默认模型，填入你的 **DeepSeek API Key** 与 Base URL（如 `https://api.deepseek.com`），点「测试连接」验证
3. 也可以直接在「AI 调用日志」里观察每次调用的 Token 与耗时

### Windows 一键启动（可选）

项目根目录提供了两个批处理脚本，双击即可：

- `start-backend.bat`：初始化数据库并启动后端
- `start-frontend.bat`：首次运行自动安装依赖并启动前端

## 接口说明

### 通用约定

- **Base URL**：`http://127.0.0.1:8000/api`
- **认证方式**：除注册/登录外，均需在请求头携带 `Authorization: Bearer <token>`（token 由登录接口返回）
- **响应格式**：统一为 `{"code": 0, "msg": "ok", "data": {...}}`
  - `code = 0`：成功
  - `code ≠ 0`：失败，`msg` 为错误描述
- **分页参数**：`page`（页码，从 1 开始，默认 1）、`size`（每页条数，默认 10）；分页结果形如 `{"total": n, "items": [...], "page": p, "size": s}`
- 完整可交互文档见 http://127.0.0.1:8000/docs

### 基础接口

| 方法 | 路径 | 说明 | 权限 |
|---|---|---|---|
| GET | `/` | 应用信息 | 公开 |
| GET | `/health` | 健康检查 | 公开 |
| GET | `/docs` | Swagger 接口文档 | 公开 |

### 认证 `/api/auth`

| 方法 | 路径 | 说明 | 请求参数 |
|---|---|---|---|
| POST | `/api/auth/register` | 注册 | `username`*, `password`*, `nickname?`, `email?` |
| POST | `/api/auth/login` | 登录 | `username`*, `password`* → `{token, user}` |
| GET | `/api/auth/me` | 当前用户信息 | - |
| PUT | `/api/auth/me` | 更新个人信息 | `nickname?`, `email?`, `avatar?` |
| PUT | `/api/auth/me/password` | 修改密码 | `old_password`*, `new_password`* |

### 用户端 · 训练 `/api/user/training`

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/user/training/jobs` | 岗位 + 技术方向树（训练首页选择） |
| POST | `/api/user/training/sessions` | 创建训练会话（`job_id`*, `direction_id?`, `difficulty?`=2, `count?`=3，1~20 题） |
| GET | `/api/user/training/sessions` | 训练会话列表（`page`, `size`, `status?`） |
| GET | `/api/user/training/sessions/{session_id}` | 会话详情（含逐题数据） |
| DELETE | `/api/user/training/sessions/{session_id}` | 删除会话（级联清理错题/计划/双日志） |
| GET | `/api/user/training/sessions/{session_id}/next-question` | 获取下一题 |
| POST | `/api/user/training/sessions/{session_id}/questions/{sq_id}/answer` | 提交作答（`answer`*，触发 AI 追问） |
| POST | `/api/user/training/sessions/{session_id}/questions/{sq_id}/follow-up` | 提交追问回答（`response`*，触发 AI 评分） |
| POST | `/api/user/training/sessions/{session_id}/finish` | 结束训练，生成整场报告 |
| GET | `/api/user/training/sessions/{session_id}/report` | 获取报告 + 能力雷达 |

### 用户端 · 错题本 `/api/user/wrong-questions`

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | `/api/user/wrong-questions` | 收藏错题（`session_question_id`*） |
| GET | `/api/user/wrong-questions` | 错题列表（`page`, `size`, `keyword?`） |
| DELETE | `/api/user/wrong-questions/{wrong_id}` | 移除错题 |
| POST | `/api/user/wrong-questions/{wrong_id}/review` | 复盘打卡（review_count +1） |
| GET | `/api/user/wrong-questions/stats` | 错题统计（total / reviewed / pending_review） |

### 用户端 · 统计与学习建议

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/user/stats/radar` | 能力雷达（历史全部已评分题的五维聚合） |
| POST | `/api/study/advice` | AI 生成学习建议（`session_id?`，基于雷达 + 薄弱项，自动落库学习计划） |
| GET | `/api/learning-plans` | 学习计划列表（`page`, `size`） |
| GET | `/api/study/advice/latest` | 最新一条学习建议 |

### 管理端 · 用户管理 `/api/admin/users`

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/admin/users` | 用户列表（`page`, `size`, `keyword?`, `status?`, `role?`） |
| POST | `/api/admin/users` | 创建用户 |
| PUT | `/api/admin/users/{user_id}` | 更新用户（`nickname?`, `email?`, `role?`） |
| PUT | `/api/admin/users/{user_id}/status` | 启用/禁用（`status`: 1 / 0） |
| PUT | `/api/admin/users/{user_id}/reset-password` | 重置密码（`new_password`*） |

### 管理端 · 岗位与方向 `/api/admin/jobs`

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/admin/jobs` | 岗位列表（`keyword?`） |
| POST | `/api/admin/jobs` | 创建岗位（`name`*, `description?`） |
| PUT | `/api/admin/jobs/{job_id}` | 更新岗位（`name?`, `description?`, `sort_order?`） |
| DELETE | `/api/admin/jobs/{job_id}` | 删除岗位 |
| GET | `/api/admin/jobs/{job_id}/directions` | 方向列表 |
| POST | `/api/admin/directions` | 创建方向（`job_id`*, `name`*, `description?`） |
| PUT | `/api/admin/directions/{dir_id}` | 更新方向 |
| DELETE | `/api/admin/directions/{dir_id}` | 删除方向 |

### 管理端 · 题库管理 `/api/admin/questions`

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/admin/questions` | 题目列表（`page`, `size`, `jobId?`, `directionId?`, `difficulty?`, `type?`, `source?`, `status?`, `keyword?`） |
| GET | `/api/admin/questions/{question_id}` | 题目详情 |
| POST | `/api/admin/questions` | 创建题目（`job_id`*, `title`*, `direction_id?`, `difficulty?`=2, `type?`=THEORY, `answer?`, `analysis?`, `keywords?`） |
| PUT | `/api/admin/questions/{question_id}` | 更新题目 |
| DELETE | `/api/admin/questions/{question_id}` | 删除题目 |
| PUT | `/api/admin/questions/{question_id}/status` | 启用/禁用（`status`: 1 / 0） |
| POST | `/api/admin/questions/batch` | 批量导入 `[{job_id, title, ...}]` |
| POST | `/api/admin/questions/ai-generate` | AI 辅助生成题目草稿（`job_id`*, `direction_id?`, `difficulty?`=2, `count?`=5, `topics?`），管理端确认后调批量导入落库 |

### 管理端 · AI 模型配置 `/api/admin/models`

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/admin/models` | 模型列表（api_key 脱敏展示） |
| POST | `/api/admin/models` | 创建模型（OpenAI 兼容） |
| PUT | `/api/admin/models/{model_id}` | 更新模型（api_key 留空则不修改） |
| DELETE | `/api/admin/models/{model_id}` | 删除模型 |
| PUT | `/api/admin/models/{model_id}/default` | 设为默认模型 |
| POST | `/api/admin/models/{model_id}/test` | 连通性测试（最小请求 + 计时 + 写 AI 日志） |

### 管理端 · Prompt 模板 `/api/admin/prompts`

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/admin/prompts` | 模板列表（`scene?`） |
| POST | `/api/admin/prompts` | 创建模板 |
| PUT | `/api/admin/prompts/{prompt_id}` | 更新模板 |
| PUT | `/api/admin/prompts/{prompt_id}/activate` | 启用（同场景其余模板自动停用） |
| DELETE | `/api/admin/prompts/{prompt_id}` | 删除模板 |

### 管理端 · AI 调用日志 `/api/admin/ai-logs`

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/admin/ai-logs` | 日志列表（`page`, `size`, `user_id?`, `model_name?`, `scene?`, `success?`, `has_tool_calls?`, `start?`, `end?`） |
| GET | `/api/admin/ai-logs/{log_id}` | 日志详情（含请求/响应快照） |
| GET | `/api/admin/ai-logs/stats/overview` | 总览（总量/成功率/Token/平均耗时/工具调用数） |
| GET | `/api/admin/ai-logs/stats/trend` | 趋势（`range`: hour / day，最近 48 个桶） |
| GET | `/api/admin/ai-logs/stats/by-model` | 按模型统计 |

### 管理端 · 工具调用日志 `/api/admin/tool-logs`

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/admin/tool-logs` | 工具日志列表（`page`, `size`, `tool_name?`, `success?`, `session_id?`） |
| GET | `/api/admin/tool-logs/stats` | 工具统计（按工具名聚合） |

## 部署方式

### 方式一：本地 / 开发环境

见上方「快速开始」——后端 `uvicorn` 开发服务器 + 前端 Vite dev server（`/api` 自动代理）。

### 方式二：生产部署（Nginx + uvicorn + MySQL）

#### 1. 构建前端

```bash
cd frontend
npm install
npm run build        # 产物在 frontend/dist
```

#### 2. 部署后端

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/init_db.py
python scripts/seed.py

# 生产运行（关闭 reload）
nohup python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 &
```

> 生产环境建议使用进程守护：Systemd（Linux）、Supervisor，或 Windows 服务。

#### 3. Nginx 配置示例

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端静态资源
    root /var/www/AI-Interview-Assistant/frontend/dist;
    index index.html;

    # Vue Router history 模式回退
    location / {
        try_files $uri $uri/ /index.html;
    }

    # 后端 API 反向代理
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
    }
}
```

重新加载 Nginx 后访问 `http://your-domain.com` 即可。

#### 4. 生产环境注意

- **数据库**：确认 MySQL 已建好库并配置 `backend/.env` 的 `DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME`
- **JWT 密钥**：务必修改 `backend/.env` 中的 `JWT_SECRET` 为一个长随机串
- **CORS**：`CORS_ORIGINS` 需包含前端实际访问域名
- **HTTPS**：建议通过 Nginx 或云负载均衡启用 HTTPS

## 目录结构

```
AI-Interview-Assistant/
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI 入口
│   │   ├── config.py                  # 配置（读 .env）
│   │   ├── api/                       # 路由：auth / admin / user
│   │   ├── services/
│   │   │   ├── ai/                    # ChatService、Tool Calling、6 大场景服务
│   │   │   └── training_service.py    # 训练流程编排
│   │   ├── models/                    # SQLAlchemy ORM
│   │   └── schemas/                   # Pydantic 校验模型
│   ├── scripts/
│   │   ├── init_db.py                 # 建库 + alembic 迁移
│   │   └── seed.py                    # 初始化种子数据
│   ├── alembic/                       # 数据库迁移
│   ├── .env.example                   # 环境变量示例
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/                       # Axios 接口封装
│   │   ├── views/user/                # 用户端页面
│   │   ├── views/admin/               # 管理端页面
│   │   ├── components/                # 雷达图/评分卡片/折叠答案/Markdown
│   │   ├── stores/                    # Pinia 状态
│   │   └── router/                    # 路由
│   ├── vite.config.js                 # 开发代理 /api → 8000
│   └── package.json
├── start-backend.bat                  # Windows 一键启动后端
├── start-frontend.bat                 # Windows 一键启动前端
└── README.md
```

## 常见问题

- **MySQL 连接失败**：确认 `backend/.env` 的 `DB_PASSWORD` 正确；MySQL8 需要 `cryptography`（已包含在 requirements 中）。
- **AI 调用报错**：先在管理端「模型配置」测试连接；如输出格式频繁解析失败，可调整对应场景的 Prompt 模板。
- **uvicorn 安装失败**：Python 3.14 若缺少 C 扩展 wheel，改用 `pip install uvicorn`（纯 Python 版）。
- **前端接口 404**：确认后端在 8000 端口运行，Vite 已将 `/api` 代理到后端；生产环境确认 Nginx 的 `/api` 代理配置。
- **无法登录管理端**：种子账号 `admin / admin123`，如已删除可重新执行 `python scripts/seed.py`。

## License

本项目仅供学习与个人使用，无内置授权协议。
