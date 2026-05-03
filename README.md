# 二手书回收流转系统

一个基于 Python Flask 和 Vue.js 的全栈二手书回收平台，实现扫码估价、回收下单、书籍质检、定价上架、用户购买、积分抵扣、发货跟踪等核心功能。

## 项目特点

- 📚 完整的二手书回收流转流程
- 🔍 支持扫码估价功能
- 💳 积分抵扣支付系统
- 📦 完整的订单管理和物流跟踪
- 👥 多角色权限管理（用户/工作人员/管理员）
- 🎨 现代化的前后端分离架构

## 技术栈

### 后端
- **框架**: Flask 2.3.3
- **数据库**: MySQL (SQLAlchemy ORM)
- **认证**: JWT (Flask-JWT-Extended)
- **迁移**: Flask-Migrate
- **跨域**: Flask-CORS

### 前端
- **框架**: Vue 3.3.4
- **构建工具**: Vite 4.4.9
- **状态管理**: Pinia 2.1.6
- **路由**: Vue Router 4.2.4
- **UI 组件**: Element Plus 2.3.12
- **HTTP 客户端**: Axios 1.5.0

## 功能模块

### 1. 用户模块
- 用户注册/登录
- 个人信息管理
- 积分查询与明细
- 密码修改

### 2. 扫码估价模块
- ISBN 扫码/输入查询
- 根据品相智能估价
- 估价规则：全新8折、九成新6折、良好4折、一般2折、较差1折

### 3. 回收下单模块
- 选择回收书籍
- 填写收货地址
- 提交回收订单
- 回收成功获得积分（1元=10积分）

### 4. 书籍商城模块
- 书籍列表展示
- 分类筛选
- 搜索功能
- 书籍详情查看
- 加入购物车/立即购买

### 5. 订单管理模块
- 订单列表查看
- 订单详情
- 订单状态跟踪
- 物流信息查询

### 6. 积分抵扣模块
- 积分查询
- 积分明细
- 购买时积分抵扣（1积分=0.01元）

### 7. 管理后台模块
- **书籍管理**: 添加/编辑/下架书籍
- **订单管理**: 状态更新、物流录入
- **用户管理**: 用户角色分配
- **质检管理**: 书籍质量检查、定价上架

## 项目结构

```
50308/
├── backend/                    # 后端项目
│   ├── app/
│   │   ├── routes/            # API 路由
│   │   │   ├── __init__.py
│   │   │   ├── auth.py        # 认证相关 API
│   │   │   ├── books.py       # 书籍相关 API
│   │   │   ├── orders.py      # 订单相关 API
│   │   │   └── users.py       # 用户相关 API
│   │   ├── __init__.py        # Flask 应用初始化
│   │   └── models.py          # 数据库模型
│   ├── migrations/             # 数据库迁移
│   ├── alembic.ini             # Alembic 配置
│   ├── config.py               # 应用配置
│   ├── init_db.py              # 数据库初始化脚本
│   ├── requirements.txt        # Python 依赖
│   ├── run.py                  # 启动文件
│   └── .env                    # 环境变量
├── frontend/                   # 前端项目
│   ├── src/
│   │   ├── api/                # API 封装
│   │   │   ├── auth.js
│   │   │   ├── books.js
│   │   │   ├── orders.js
│   │   │   ├── request.js      # Axios 封装
│   │   │   └── users.js
│   │   ├── components/         # 公共组件
│   │   │   └── Layout.vue      # 布局组件
│   │   ├── router/             # 路由配置
│   │   │   └── index.js
│   │   ├── stores/             # Pinia 状态管理
│   │   │   └── user.js
│   │   ├── views/              # 页面组件
│   │   │   ├── admin/          # 管理后台页面
│   │   │   │   ├── Admin.vue
│   │   │   │   ├── Books.vue
│   │   │   │   ├── Orders.vue
│   │   │   │   ├── Quality.vue
│   │   │   │   └── Users.vue
│   │   │   ├── Login.vue
│   │   │   ├── Register.vue
│   │   │   ├── Home.vue
│   │   │   ├── Scan.vue
│   │   │   ├── Books.vue
│   │   │   ├── BookDetail.vue
│   │   │   ├── Recycle.vue
│   │   │   ├── Orders.vue
│   │   │   ├── OrderDetail.vue
│   │   │   └── Profile.vue
│   │   ├── App.vue
│   │   └── main.js
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## 快速开始

### 环境准备
- Python 3.8+
- Node.js 16+
- MySQL 5.7+

### 后端安装

1. 进入后端目录
```bash
cd backend
```

2. 创建虚拟环境
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. 安装依赖
```bash
pip install -r requirements.txt
```

4. 配置数据库

修改 `.env` 文件中的数据库连接信息：
```env
DATABASE_URL=mysql://用户名:密码@localhost/second_hand_books
```

5. 创建数据库
```sql
CREATE DATABASE second_hand_books CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

6. 初始化数据库
```bash
python init_db.py
```

7. 启动后端服务
```bash
python run.py
```

后端服务将在 `http://localhost:5000` 启动

### 前端安装

1. 进入前端目录
```bash
cd frontend
```

2. 安装依赖
```bash
npm install
```

3. 启动开发服务器
```bash
npm run dev
```

前端服务将在 `http://localhost:3000` 启动

## 默认账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |
| 工作人员 | staff | staff123 |
| 测试用户 | test | test123 |

## API 文档

### 认证模块
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `GET /api/auth/me` - 获取当前用户信息
- `PUT /api/auth/profile` - 更新用户信息

### 书籍模块
- `POST /api/books/scan` - 扫码查询书籍
- `POST /api/books/estimate` - 估价计算
- `GET /api/books` - 获取书籍列表
- `GET /api/books/:id` - 获取书籍详情
- `POST /api/books` - 添加书籍（管理员）
- `PUT /api/books/:id` - 更新书籍（管理员）
- `POST /api/books/:id/quality-check` - 添加质检记录（管理员）

### 订单模块
- `GET /api/orders` - 获取订单列表
- `GET /api/orders/:id` - 获取订单详情
- `POST /api/orders/recycle` - 创建回收订单
- `POST /api/orders/purchase` - 创建购买订单
- `PUT /api/orders/:id/status` - 更新订单状态（管理员）
- `PUT /api/orders/:id/shipping` - 更新物流信息（管理员）

### 用户模块
- `GET /api/users/profile` - 获取用户信息
- `PUT /api/users/profile` - 更新用户信息
- `GET /api/users/points` - 获取积分
- `GET /api/users/points-history` - 获取积分明细
- `GET /api/users/orders` - 获取用户订单
- `GET /api/users` - 获取用户列表（管理员）
- `PUT /api/users/:id/role` - 更新用户角色（管理员）

## 数据库模型

### User (用户表)
- `id` - 主键
- `username` - 用户名
- `email` - 邮箱
- `password_hash` - 密码哈希
- `phone` - 手机号
- `points` - 积分
- `role` - 角色

### Book (书籍表)
- `id` - 主键
- `isbn` - ISBN号
- `title` - 书名
- `author` - 作者
- `publisher` - 出版社
- `publish_date` - 出版日期
- `description` - 简介
- `cover_image` - 封面图片
- `category` - 分类
- `status` - 状态

### BookPrice (书籍价格表)
- `id` - 主键
- `book_id` - 书籍ID
- `original_price` - 原价
- `estimated_price` - 估价
- `final_price` - 最终售价
- `quality_condition` - 品相

### Order (订单表)
- `id` - 主键
- `order_number` - 订单号
- `user_id` - 用户ID
- `order_type` - 订单类型（recycle/purchase）
- `status` - 订单状态
- `total_amount` - 总金额
- `points_used` - 使用积分
- `final_amount` - 实付金额
- `shipping_address` - 收货地址
- `shipping_company` - 物流公司
- `tracking_number` - 运单号

### QualityCheck (质检记录表)
- `id` - 主键
- `book_id` - 书籍ID
- `checker_id` - 质检人ID
- `condition` - 品相
- `notes` - 备注
- `is_passed` - 是否通过

### PointsHistory (积分历史表)
- `id` - 主键
- `user_id` - 用户ID
- `points` - 积分数量（正为获得，负为抵扣）
- `type` - 类型（earn/deduction）
- `description` - 描述
- `order_id` - 关联订单ID

## 开发计划

- [ ] 集成二维码扫描功能
- [ ] 添加支付系统
- [ ] 实现消息通知
- [ ] 添加数据分析仪表盘
- [ ] 优化移动端体验
- [ ] 添加书籍推荐功能

## 许可证

MIT License
