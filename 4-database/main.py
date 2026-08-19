from fastapi import FastAPI, HTTPException  
from pydantic import BaseModel 
from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.orm import sessionmaker, DeclarativeBase

SQLALCHEMY_DATABASE_URL = "sqlite:///task.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

class TaskDB(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    done = Column(Boolean, default=False)

Base.metadata.create_all(bind=engine)
app = FastAPI()

class Task(BaseModel):
    title: str
    done: bool = False

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/tasks")
def list_tasks():
    db = SessionLocal()
    tasks = db.query(TaskDB).all()
    db.close()
    return [{"id": t.id, "title": t.title, "done": t.done} for t in tasks]


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    db = SessionLocal()
    task = db.query(TaskDB).filter(TaskDB.id == task_id).first()
    db.close()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"id": task.id, "title": task.title, "done": task.done}

@app.post("/tasks")
def create_task(task: Task):
    db = SessionLocal()
    new_task = TaskDB(title=task.title, done=task.done)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    db.close()
    return {"id": new_task.id, "title": new_task.title, "done": new_task.done}

@app.delete("/tasks{task_id}")
def delete_task(task_id: int):
    db = SessionLocal()
    task = db.query(TaskDB).filter(TaskDB.id == task_id).first()
    if not task:
        db.close()
        raise HTTPException(status_code=404, detail= "Task not found")
    db.delete(task)
    db.commit()
    db.close()
    return {"message" "Deleted"}