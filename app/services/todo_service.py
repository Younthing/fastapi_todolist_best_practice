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


