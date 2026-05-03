# 渔船进出港报备系统

一个基于Python Flask后端和Vue.js前端的全栈Web应用，用于渔业港口数字化监管。

## 功能特性

### 核心功能模块

1. **渔船档案登记** - 管理渔船基本信息，包括船舶参数、船主信息、证件有效期等
2. **进出港自助报备** - 渔船进出港报备申请、核实、取消流程管理
3. **船员名单核实** - 船员信息管理、批量核实、证书有效期管理
4. **渔获物扫码登记** - 渔获物扫码登记、种类统计、重量管理
5. **休渔期违规预警** - 休渔期管理、违规自动预警、预警处理流程
6. **港口泊位调度** - 泊位管理、泊位分配、使用状态监控
7. **作业报表统计** - 数据仪表盘、趋势分析、月度报表、各类统计图表

## 技术架构

### 后端技术栈
- **框架**: Flask 2.3.3
- **ORM**: SQLAlchemy 2.0
- **数据库迁移**: Flask-Migrate
- **跨域处理**: Flask-CORS
- **认证**: Flask-JWT-Extended

### 前端技术栈
- **框架**: Vue.js 3
- **构建工具**: Vite
- **UI组件库**: Element Plus
- **路由**: Vue Router 4
- **HTTP客户端**: Axios
- **图表**: ECharts

## 项目结构

```
50303/
├── backend/                    # 后端目录
│   ├── app.py                 # Flask应用入口
│   ├── config.py              # 配置文件
│   ├── models.py              # 数据库模型
│   ├── init_db.py             # 数据库初始化脚本
│   ├── requirements.txt       # Python依赖
│   └── routes/                # API路由
│       ├── __init__.py
│       ├── vessel_routes.py   # 渔船管理API
│       ├── report_routes.py   # 报备管理API
│       ├── crew_routes.py     # 船员管理API
│       ├── catch_routes.py    # 渔获物管理API
│       ├── alert_routes.py    # 预警管理API
│       ├── berth_routes.py    # 泊位管理API
│       └── report_stat_routes.py  # 统计报表API
│
├── frontend/                   # 前端目录
│   ├── package.json           # 前端依赖
│   ├── vite.config.js         # Vite配置
│   ├── index.html             # HTML入口
│   └── src/
│       ├── main.js            # Vue入口
│       ├── App.vue            # 根组件
│       ├── api/               # API接口封装
│       │   └── index.js
│       ├── router/            # 路由配置
│       │   └── index.js
│       └── views/             # 视图组件
│           ├── Dashboard.vue          # 仪表盘
│           ├── vessels/               # 渔船管理
│           │   ├── VesselList.vue
│           │   └── VesselForm.vue
│           ├── reports/               # 报备管理
│           │   ├── ReportList.vue
│           │   └── ReportForm.vue
│           ├── crew/                  # 船员管理
│           │   ├── CrewList.vue
│           │   └── CrewVerify.vue
│           ├── catch/                 # 渔获物管理
│           │   ├── CatchList.vue
│           │   └── CatchScan.vue
│           ├── alerts/                # 预警管理
│           │   ├── AlertList.vue
│           │   └── FishingSeason.vue
│           ├── berths/                # 泊位管理
│           │   ├── BerthList.vue
│           │   └── BerthAssign.vue
│           └── statistics/            # 统计报表
│               ├── Overview.vue
│               └── MonthlyReport.vue
│
├── LICENSE
└── README.md
```

## 快速开始

### 环境要求

- Python 3.8+
- Node.js 16+
- npm 或 yarn

### 后端启动步骤

1. **进入后端目录**
```bash
cd backend
```

2. **创建虚拟环境（推荐）**
```bash
python -m venv venv
```

3. **激活虚拟环境**
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

4. **安装依赖**
```bash
pip install -r requirements.txt
```

5. **初始化数据库**
```bash
python init_db.py
```

6. **启动后端服务**
```bash
python app.py
```

后端服务将在 `http://localhost:5000` 启动

### 前端启动步骤

1. **进入前端目录**
```bash
cd frontend
```

2. **安装依赖**
```bash
npm install
```

3. **启动开发服务器**
```bash
npm run dev
```

前端服务将在 `http://localhost:3000` 启动

4. **构建生产版本**
```bash
npm run build
```

## API接口说明

### 基础API路径
- 后端API: `http://localhost:5000/api`
- 前端代理: `/api` (自动代理到后端)

### 主要API端点

| 模块 | 端点 | 方法 | 说明 |
|------|------|------|------|
| 渔船管理 | `/api/vessels/` | GET | 获取渔船列表 |
| 渔船管理 | `/api/vessels/` | POST | 新建渔船 |
| 渔船管理 | `/api/vessels/<id>` | GET | 获取渔船详情 |
| 渔船管理 | `/api/vessels/<id>` | PUT | 更新渔船 |
| 渔船管理 | `/api/vessels/<id>` | DELETE | 停用渔船 |
| 报备管理 | `/api/reports/` | GET/POST | 报备列表/新建 |
| 报备管理 | `/api/reports/<id>/verify` | POST | 核实报备 |
| 报备管理 | `/api/reports/<id>/cancel` | POST | 取消报备 |
| 船员管理 | `/api/crew/` | GET/POST | 船员列表/新建 |
| 船员管理 | `/api/crew/verify-batch` | POST | 批量核实 |
| 渔获物管理 | `/api/catch/scan` | POST | 扫码登记 |
| 预警管理 | `/api/alerts/` | GET/POST | 预警列表/新建 |
| 预警管理 | `/api/alerts/check-fishing-season` | POST | 检查休渔期违规 |
| 泊位管理 | `/api/berths/assign` | POST | 分配泊位 |
| 统计报表 | `/api/statistics/dashboard` | GET | 仪表盘数据 |
| 统计报表 | `/api/statistics/monthly-report` | GET | 月度报表 |

## 数据库模型

### 主要数据表

1. **vessels** (渔船表)
   - 渔船编号、名称、船主信息、船舶参数、状态等

2. **port_reports** (进出港报备表)
   - 报备编号、渔船ID、报备类型、港口、目的、状态等

3. **crews** (船员表)
   - 姓名、身份证号、职位、证书信息、核实状态等

4. **catch_registrations** (渔获物登记表)
   - 登记编号、渔船ID、种类、重量、扫码时间等

5. **alerts** (预警表)
   - 预警编号、类型、渔船ID、描述、处理状态等

6. **berths** (泊位表)
   - 泊位编号、位置、尺寸、最大吨位、状态等

7. **berth_assignments** (泊位分配表)
   - 分配编号、泊位ID、渔船ID、使用时间、状态等

## 配置说明

### 后端配置 (backend/config.py)

主要配置项：
- `SECRET_KEY`: Flask密钥
- `SQLALCHEMY_DATABASE_URI`: 数据库连接URI
- `JWT_SECRET_KEY`: JWT密钥
- `FISHING_SEASON_START/END`: 休渔期配置

### 前端代理配置 (frontend/vite.config.js)

API请求自动代理到后端：
```javascript
proxy: {
  '/api': {
    target: 'http://localhost:5000',
    changeOrigin: true
  }
}
```

## 功能演示

启动系统后，访问 `http://localhost:3000` 即可使用：

1. **仪表盘** - 查看整体数据概览、趋势图表、最新预警
2. **渔船管理** - 查看、新增、编辑渔船档案
3. **进出港报备** - 提交报备申请、核实报备
4. **船员管理** - 管理船员信息、批量核实
5. **渔获物登记** - 扫码登记渔获物信息
6. **预警管理** - 处理违规预警、管理休渔期
7. **泊位调度** - 管理泊位、分配泊位
8. **统计报表** - 查看数据趋势、月度报表

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交Issue。
