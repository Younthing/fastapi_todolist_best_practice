app
├── __init__.py               # 将 'app' 目录标记为Python包
├── main.py                   # ⭐️ 应用主入口：创建FastAPI实例，挂载顶层中间件和API路由。

├── apis                      #  api 层：负责处理所有传入的HTTP请求，并返回HTTP响应。
│   ├── __init__.py
│   ├── deps.py               # 依赖注入：存放API层级的依赖项，如获取当前用户、分页参数等。
│   └── v1                    # API版本控制：允许API在未来进行迭代和演进，而不破坏旧版本的客户端。
│       ├── __init__.py
│       ├── api.py            # v1版本的API路由聚合点：将所有v1版本的端点（endpoints）统一注册到这里。
│       └── endpoints         # 端点目录：按资源（resource）对API端点进行分组。
│           ├── __init__.py
│           └── todos.py      # 'todos' 资源的具体API端点（例如 GET /todos, POST /todos）。

├── core                      # 核心模块：存放应用的全局配置和核心功能。
│   ├── __init__.py
│   └── config.py             # 配置文件：管理环境变量、密钥、数据库URL等全局配置。

├── db                        # 数据库模块：处理所有与数据库相关的设置和初始化。
│   ├── database.py           # 数据库会话管理：定义数据库引擎和会话（Session）的创建与管理逻辑。
│   └── init_db.py            # 数据库初始化脚本：（可选）用于在应用启动时创建表或填充初始数据。

├── models                    # 数据模型层：定义与数据库表结构映射的ORM模型（例如SQLAlchemy模型）。
│   ├── __init__.py
│   └── todo.py               # 'todo' 数据模型：定义了 'todos' 表的结构，字段和类型。

├── schemas                   # 数据校验层：定义API数据传输对象（DTOs），使用Pydantic进行数据验证、序列化和文档生成。
│   ├── __init__.py
│   └── todos.py              # 'todos' 相关的Pydantic模型：定义了创建、更新、读取 'todo' 时的数据结构。

├── services                  # 业务逻辑层：封装核心业务规则和逻辑，是应用的大脑。
│   ├── __init__.py
│   └── todo_service.py       # 'todo' 相关的业务逻辑：处理所有与 'todo' 资源相关的复杂操作（如创建待办事项前的校验）。

└── repositories              # 数据仓库层：抽象数据访问逻辑，将业务逻辑与数据源（数据库）解耦。
    ├── __init__.py
    └── todo_repository.py    # 'todo' 数据仓库：提供对 'todo' 数据模型的CRUD（增删改查）操作接口。

