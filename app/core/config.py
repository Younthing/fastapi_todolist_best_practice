from pydantic import BaseModel


class Settings(BaseModel):
    PROJECT_NAME: str = "Todo App"
    DATABASE_URL: str = "sqlite:///./todo.db"


settings = Settings()