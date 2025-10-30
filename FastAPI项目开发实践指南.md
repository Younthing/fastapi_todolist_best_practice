# FastAPI项目开发实践指南：从零开始构建Todo应用

本指南将带您一步步构建一个完整的FastAPI Todo应用，遵循最佳实践和分层架构设计。我们将从环境设置开始，逐步实现所有功能模块。

## 第1步：环境准备与项目初始化

### 1.1 安装uv工具

首先需要安装uv，这是一个极快的Python包安装器和解析器：

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# 或者使用pip安装
pip install uv
```

### 1.2 初始化项目

使用uv初始化项目：

```bash
# 创建项目目录并初始化
mkdir fastapi-todo-app
cd fastapi-todo-app

# 使用uv初始化项目
uv init

# 创建应用目录结构
mkdir app
mkdir app/apis
mkdir app/apis/v1
mkdir app/apis/v1/endpoints
mkdir app/core
mkdir app/db
mkdir app/models
mkdir app/schemas
mkdir app/repositories
mkdir app/services
```

### 1.3 安装依赖

使用uv安装项目依赖：

```bash
# 安装FastAPI及相关依赖
uv add fastapi[standard] sqlalchemy pydantic-settings
```

这将自动更新 `pyproject.toml` 文件并生成 `uv.lock` 锁文件。

## 第2步：配置核心模块

### 2.1 创建配置文件

创建 `app/core/config.py`：

```python
from pydantic import BaseModel


class Settings(BaseModel):
    PROJECT_NAME: str = "Todo App"
    DATABASE_URL: str = "sqlite:///./todo.db"


settings = Settings()
```

### 2.2 创建数据库配置

创建 `app/db/database.py`：

```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# 创建数据库引擎
engine = create_engine(settings.DATABASE_URL, connect_args={"check_same_thread": False})

# 创建SessionLocal类
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建Base类
Base = declarative_base()
```

## 第3步：定义数据模型

### 3.1 创建Todo模型

创建 `app/models/todo.py`：

```python
from sqlalchemy import Column, Integer, String, Boolean
from app.db.database import Base


class Todo(Base):
    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(String, nullable=True)
    completed = Column(Boolean, default=False)
    
    def __repr__(self):
        return f"<Todo(id={self.id}, title='{self.title}', completed={self.completed})>"
```

## 第4步：创建数据传输对象（Pydantic模型）

### 4.1 创建Todo Schema

创建 `app/schemas/todos.py`：

```python
from pydantic import BaseModel
from typing import Optional


class TodoBase(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False


class TodoCreate(TodoBase):
    pass


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class Todo(TodoBase):
    id: int

    class Config:
        from_attributes = True
```

## 第5步：实现数据访问层

### 5.1 创建Todo Repository

创建 `app/repositories/todo_repository.py`：

```python
from sqlalchemy.orm import Session
from app.models.todo import Todo
from app.schemas.todos import TodoCreate, TodoUpdate


class TodoRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_todo(self, todo_id: int):
        return self.db.query(Todo).filter(Todo.id == todo_id).first()

    def get_todos(self, skip: int = 0, limit: int = 100):
        return self.db.query(Todo).offset(skip).limit(limit).all()

    def create_todo(self, todo: TodoCreate):
        db_todo = Todo(
            title=todo.title,
            description=todo.description,
            completed=todo.completed
        )
        self.db.add(db_todo)
        self.db.commit()
        self.db.refresh(db_todo)
        return db_todo

    def update_todo(self, todo_id: int, todo_update: TodoUpdate):
        db_todo = self.db.query(Todo).filter(Todo.id == todo_id).first()
        if db_todo:
            update_data = todo_update.dict(exclude_unset=True)
            for key, value in update_data.items():
                setattr(db_todo, key, value)
            self.db.commit()
            self.db.refresh(db_todo)
        return db_todo

    def delete_todo(self, todo_id: int):
        db_todo = self.db.query(Todo).filter(Todo.id == todo_id).first()
        if db_todo:
            self.db.delete(db_todo)
            self.db.commit()
        return db_todo
```

## 第6步：实现业务逻辑层

### 6.1 创建Todo Service

创建 `app/services/todo_service.py`：

```python
from app.repositories.todo_repository import TodoRepository
from app.schemas.todos import TodoCreate, TodoUpdate


class TodoService:
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository

    def get_todo(self, todo_id: int):
        return self.todo_repository.get_todo(todo_id)

    def get_todos(self, skip: int = 0, limit: int = 100):
        return self.todo_repository.get_todos(skip, limit)

    def create_todo(self, todo: TodoCreate):
        return self.todo_repository.create_todo(todo)

    def update_todo(self, todo_id: int, todo_update: TodoUpdate):
        return self.todo_repository.update_todo(todo_id, todo_update)

    def delete_todo(self, todo_id: int):
        return self.todo_repository.delete_todo(todo_id)
```

## 第7步：实现依赖注入

### 7.1 创建依赖项

创建 `app/apis/deps.py`：

```python
from typing import Generator
from sqlalchemy.orm import Session
from app.db.database import SessionLocal


def get_db() -> Generator[Session, None, None]:
    """
    数据库会话依赖项。
    提供一个 SQLAlchemy 数据库会话，确保在使用后正确关闭。
    
    Yields:
        Session: SQLAlchemy 数据库会话对象
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

## 第8步：创建API端点

### 8.1 创建Todo API端点

创建 `app/apis/v1/endpoints/todos.py`：

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.apis.deps import get_db
from app.repositories.todo_repository import TodoRepository
from app.services.todo_service import TodoService
from app.schemas.todos import Todo, TodoCreate, TodoUpdate

router = APIRouter(prefix="/todos", tags=["todos"])


@router.get("/", response_model=List[Todo])
def read_todos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    todo_repository = TodoRepository(db)
    todo_service = TodoService(todo_repository)
    todos = todo_service.get_todos(skip=skip, limit=limit)
    return todos


@router.get("/{todo_id}", response_model=Todo)
def read_todo(todo_id: int, db: Session = Depends(get_db)):
    todo_repository = TodoRepository(db)
    todo_service = TodoService(todo_repository)
    db_todo = todo_service.get_todo(todo_id=todo_id)
    if db_todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return db_todo


@router.post("/", response_model=Todo)
def create_todo(todo: TodoCreate, db: Session = Depends(get_db)):
    todo_repository = TodoRepository(db)
    todo_service = TodoService(todo_repository)
    return todo_service.create_todo(todo=todo)


@router.put("/{todo_id}", response_model=Todo)
def update_todo(todo_id: int, todo: TodoUpdate, db: Session = Depends(get_db)):
    todo_repository = TodoRepository(db)
    todo_service = TodoService(todo_repository)
    db_todo = todo_service.update_todo(todo_id=todo_id, todo_update=todo)
    if db_todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return db_todo


@router.delete("/{todo_id}", response_model=Todo)
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    todo_repository = TodoRepository(db)
    todo_service = TodoService(todo_repository)
    db_todo = todo_service.delete_todo(todo_id=todo_id)
    if db_todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return db_todo
```

### 8.2 创建API路由聚合

创建 `app/apis/v1/api.py`：

```python
from fastapi import APIRouter
from app.apis.v1.endpoints import todos

api_router = APIRouter()

api_router.include_router(todos.router)
```

## 第9步：创建应用入口

### 9.1 创建主应用文件

创建 `app/main.py`：

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.apis.v1.api import api_router
from app.core.config import settings
from app.db.database import engine, Base

# 创建数据库表
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.PROJECT_NAME)

# 配置CORS中间件，允许所有域名访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有域名
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有HTTP方法
    allow_headers=["*"],  # 允许所有请求头
)

# 包含API路由
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def read_root():
    return {"Hello": "World"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

## 第10步：运行和测试应用

### 10.1 启动应用

使用uv运行应用：
```bash
uv run uvicorn app.main:app --reload
```

或者使用FastAPI CLI：
```bash
uv run fastapi dev app/main.py
```

### 10.2 测试API端点

应用启动后，访问以下URL进行测试：

1. 访问 `http://localhost:8000` 查看欢迎信息
2. 访问 `http://localhost:8000/health` 查看健康检查
3. 访问 `http://localhost:8000/docs` 查看自动生成的API文档

### 10.3 使用API

通过Swagger UI或Postman测试以下端点：

1. 创建Todo:
   ```
   POST /api/v1/todos/
   {
     "title": "学习FastAPI",
     "description": "掌握FastAPI框架的使用",
     "completed": false
   }
   ```

2. 获取Todos列表:
   ```
   GET /api/v1/todos/
   ```

3. 获取特定Todo:
   ```
   GET /api/v1/todos/1
   ```

4. 更新Todo:
   ```
   PUT /api/v1/todos/1
   {
     "title": "深入学习FastAPI",
     "completed": true
   }
   ```

5. 删除Todo:
   ```
   DELETE /api/v1/todos/1
   ```

## 第11步：项目优化和扩展

### 11.1 添加异常处理

在 `app/main.py` 中添加全局异常处理：

```python
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()}
    )
```

### 11.2 添加日志记录

在 `app/core/config.py` 中添加日志配置：

```python
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
```

### 11.3 添加环境变量支持

修改 `app/core/config.py` 以支持环境变量：

```python
from pydantic import BaseModel
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "Todo App"
    DATABASE_URL: str = "sqlite:///./todo.db"
    
    class Config:
        env_file = ".env"


settings = Settings()
```

创建 `.env` 文件：
```
PROJECT_NAME=My Todo App
DATABASE_URL=sqlite:///./todo.db
```

## 第12步：部署准备

### 12.1 导出依赖列表

虽然uv使用 `pyproject.toml` 和 `uv.lock` 管理依赖，但有时也需要导出requirements.txt：

```bash
uv pip compile pyproject.toml -o requirements.txt
```

### 12.2 创建Dockerfile

创建 `Dockerfile`：

```dockerfile
FROM python:3.9

WORKDIR /app

# 安装uv
RUN pip install uv

# 复制项目配置文件
COPY pyproject.toml uv.lock ./

# 使用uv安装依赖
RUN uv pip install --system --no-cache-dir .

# 复制应用代码
COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 12.3 创建docker-compose.yml

创建 `docker-compose.yml`：

```yaml
version: '3.8'
services:
  app:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - .:/app
```

## 总结

通过以上步骤，我们已经完成了一个功能完整的FastAPI Todo应用。这个应用具有以下特点：

1. **分层架构**：清晰的分层设计，便于维护和扩展
2. **依赖注入**：使用FastAPI的依赖注入系统管理数据库会话
3. **类型安全**：充分利用Python类型提示和Pydantic验证
4. **自动生成文档**：FastAPI自动生成交互式API文档
5. **错误处理**：完善的异常处理机制
6. **可扩展性**：易于添加新功能和模块

使用uv作为包管理工具带来了以下优势：

1. **极快的依赖解析和安装**：比pip快10-100倍
2. **精确的依赖锁定**：通过uv.lock确保可重现的构建
3. **现代化的Python项目管理**：符合PEP 518/621标准
4. **简化的开发工作流**：集成了虚拟环境管理、依赖安装和脚本运行

这个项目结构可以作为开发更复杂应用的基础模板。