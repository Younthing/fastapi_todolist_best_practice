from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.db.database import SessionLocal
from app.repositories.todo_repository import TodoRepository
from app.services.todo_service import TodoService
from app.schemas import todos as schemas_todos

router = APIRouter(prefix="/todos", tags=["todos"])


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/", response_model=List[schemas_todos.Todo])
def read_todos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    todo_repository = TodoRepository(db)
    todo_service = TodoService(todo_repository)
    todos = todo_service.get_todos(skip=skip, limit=limit)
    return todos


@router.get("/{todo_id}", response_model=schemas_todos.Todo)
def read_todo(todo_id: int, db: Session = Depends(get_db)):
    todo_repository = TodoRepository(db)
    todo_service = TodoService(todo_repository)
    db_todo = todo_service.get_todo(todo_id=todo_id)
    if db_todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return db_todo


@router.post("/", response_model=schemas_todos.Todo)
def create_todo(todo: schemas_todos.TodoCreate, db: Session = Depends(get_db)):
    todo_repository = TodoRepository(db)
    todo_service = TodoService(todo_repository)
    return todo_service.create_todo(todo=todo)


@router.put("/{todo_id}", response_model=schemas_todos.Todo)
def update_todo(todo_id: int, todo: schemas_todos.TodoUpdate, db: Session = Depends(get_db)):
    todo_repository = TodoRepository(db)
    todo_service = TodoService(todo_repository)
    db_todo = todo_service.update_todo(todo_id=todo_id, todo_update=todo)
    if db_todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return db_todo


@router.delete("/{todo_id}", response_model=schemas_todos.Todo)
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    todo_repository = TodoRepository(db)
    todo_service = TodoService(todo_repository)
    db_todo = todo_service.delete_todo(todo_id=todo_id)
    if db_todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return db_todo