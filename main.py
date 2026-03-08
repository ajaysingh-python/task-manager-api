from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base

app = FastAPI()

# Database setup
DATABASE_URL = "sqlite:///./tasks.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()


# Database model
class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(String)
    status = Column(String)


# Create table
Base.metadata.create_all(bind=engine)


# Request schema
class TaskCreate(BaseModel):
    title: str
    description: str
    status: str


# Create task
@app.post("/tasks")
def create_task(task: TaskCreate):

    db = SessionLocal()

    new_task = Task(
        title=task.title,
        description=task.description,
        status=task.status
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


# Get all tasks
@app.get("/tasks")
def get_tasks():

    db = SessionLocal()

    tasks = db.query(Task).all()

    return tasks


# Get single task
@app.get("/tasks/{task_id}")
def get_task(task_id: int):

    db = SessionLocal()

    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return task


# Update task
@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: TaskCreate):

    db = SessionLocal()

    db_task = db.query(Task).filter(Task.id == task_id).first()

    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    db_task.title = task.title
    db_task.description = task.description
    db_task.status = task.status

    db.commit()

    return {"message": "Task updated successfully"}


# Delete task
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):

    db = SessionLocal()

    db_task = db.query(Task).filter(Task.id == task_id).first()

    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(db_task)
    db.commit()

    return {"message": "Task deleted successfully"}