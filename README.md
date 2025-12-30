[README.md](https://github.com/user-attachments/files/24382693/README.md)
# 校园论坛人员信息管理系统

一个基于Flask的校园论坛系统，支持用户管理、帖子发布、回复互动等功能。

## 项目简介

本项目是一个完整的校园论坛系统，旨在为校园师生提供一个交流互动的平台。系统支持多种用户角色（学生、教师、管理员），具备完整的论坛功能模块。

### 主要特性

-  **多角色用户管理**：支持学生、教师、管理员三种用户类型
-  **完整论坛功能**：发帖、回复、搜索、分类等
-  **数据统计分析**：用户活跃度、帖子热度等统计
-  **权限管理**：基于角色的访问控制
-  **响应式设计**：适配不同设备屏幕
-  **数据库管理**：完整的CRUD操作和复杂查询

## 技术栈

### 后端技术
- **框架**：Flask 2.3.3
- **数据库**：SQLite3
- **ORM**：原生SQL操作
- **跨域支持**：Flask-CORS

### 前端技术
- **框架**：原生JavaScript + Bootstrap 5
- **样式**：CSS3 + Bootstrap
- **图标**：Font Awesome

### 开发工具
- **语言**：Python 3
- **环境管理**：python-dotenv
- **数据库驱动**：mysql-connector-python

## 项目结构

```
源代码/
├── app.py                 # Flask主应用
├── config.py             # 配置文件
├── database.py           # 数据库连接管理
├── database_setup.sql    # 数据库初始化脚本
├── user_manager.py       # 用户管理模块
├── post_manager.py       # 帖子管理模块
├── complex_queries.py    # 复杂查询模块
├── clear_all_data.py     # 数据清除脚本
├── check_and_init_db.py  # 数据库检查初始化
├── fix_users_data.py     # 数据修复工具
├── requirements.txt      # 依赖包列表
├── .env                  # 环境变量配置
├── forum.db             # SQLite数据库文件
├── templates/           # 前端模板
│   └── index.html      # 主页面
├── static/             # 静态文件
│   └── app.js         # 前端JavaScript
└── __pycache__/        # Python编译缓存
```

## 功能模块

### 1. 用户管理模块 (`user_manager.py`)
- 用户注册、登录、注销
- 用户信息维护
- 权限管理
- 用户状态管理（活跃、封禁、删除）

### 2. 帖子管理模块 (`post_manager.py`)
- 帖子发布、编辑、删除
- 帖子分类（讨论、问题、公告）
- 帖子状态管理（发布、删除、锁定）
- 浏览量、回复量统计

### 3. 回复管理模块
- 回复发布、删除
- 嵌套回复支持
- 回复状态管理

### 4. 复杂查询模块 (`complex_queries.py`)
- 用户活跃度统计
- 帖子热度分析
- 搜索功能实现
- 数据报表生成

### 5. 系统管理工具
- `clear_all_data.py`：数据清除脚本
- `check_and_init_db.py`：数据库初始化检查
- `fix_users_data.py`：数据修复工具

## 数据库设计

### 主要数据表

#### 1. 用户表 (users)
- 用户基本信息（用户名、密码、邮箱、真实姓名、学号）
- 用户类型（student、teacher、admin）
- 用户状态（active、banned、deleted）

#### 2. 帖子表 (posts)
- 帖子基本信息（标题、内容、类型）
- 帖子状态（published、deleted、locked）
- 统计信息（浏览量、回复量）

#### 3. 回复表 (replies)
- 回复内容
- 父回复ID（支持嵌套回复）
- 回复状态管理

#### 4. 用户禁言表 (user_bans)
- 禁言记录管理
- 禁言类型（临时、永久）
- 禁言状态跟踪

#### 5. 用户操作日志表 (user_logs)
- 用户操作记录
- 操作类型和时间戳

## 安装与运行

### 环境要求
- Python 3.7+
- pip 包管理工具

### 安装步骤

1. **克隆项目**
```bash
git clone <项目地址>
cd 源代码
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **初始化数据库**
```bash
python check_and_init_db.py
```

4. **启动应用**
```bash
python app.py
```

5. **访问系统**
打开浏览器访问：`http://localhost:5000`

### 配置说明

编辑 `.env` 文件进行环境配置：
```env
DEBUG=True
SECRET_KEY=your_secret_key
DATABASE_URL=sqlite:///forum.db
```

## API接口文档

### 用户管理接口

#### 用户注册
```http
POST /api/users/register
Content-Type: application/json

{
    "username": "testuser",
    "password": "password123",
    "real_name": "测试用户",
    "user_type": "student",
    "email": "test@example.com",
    "student_id": "20230001"
}
```

#### 用户登录
```http
POST /api/users/login
Content-Type: application/json

{
    "username": "testuser",
    "password": "password123"
}
```

#### 获取用户信息
```http
GET /api/users/{user_id}
```

### 帖子管理接口

#### 发布帖子
```http
POST /api/posts/create
Content-Type: application/json

{
    "user_id": 1,
    "title": "测试帖子标题",
    "content": "帖子内容",
    "post_type": "discussion"
}
```

#### 获取帖子列表
```http
GET /api/posts?page=1&limit=10&type=discussion
```

#### 获取帖子详情
```http
GET /api/posts/{post_id}
```

### 回复管理接口

#### 发布回复
```http
POST /api/replies/create
Content-Type: application/json

{
    "post_id": 1,
    "user_id": 1,
    "content": "回复内容",
    "parent_reply_id": null
}
```

## 系统工具

### 数据清除工具
```bash
python clear_all_data.py
```
功能：删除所有用户、帖子、回复等数据，保留管理员账户。

### 数据库初始化检查
```bash
python check_and_init_db.py
```
功能：检查数据库连接和表结构，自动初始化缺失的表。

### 数据修复工具
```bash
python fix_users_data.py
```
功能：修复用户数据中的异常和错误。

## 开发指南

### 代码规范
- 遵循PEP 8 Python代码规范
- 使用有意义的变量和函数名
- 添加必要的注释和文档字符串

### 数据库操作
- 使用参数化查询防止SQL注入
- 及时关闭数据库连接
- 使用事务确保数据一致性

### 错误处理
- 统一的错误响应格式
- 详细的错误日志记录
- 用户友好的错误提示

## 部署说明

### 生产环境部署
1. 修改配置中的DEBUG为False
2. 设置强密码的SECRET_KEY
3. 使用生产级数据库（如MySQL）
4. 配置Web服务器（如Nginx + Gunicorn）

## 联系方式

naunnn@icloud.com

---

**最后更新**：2024年12月30日
