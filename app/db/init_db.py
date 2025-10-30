from app.db.database import Base, engine
from app.models import todo

def init_db():
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

if __name__ == "__main__":
    init_db()