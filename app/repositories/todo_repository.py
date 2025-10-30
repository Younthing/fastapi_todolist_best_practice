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