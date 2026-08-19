from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

tasks = []
next_id = 1

class Task(BaseModel):
    title: str
    done: bool = False
    model_config = {"extra": "forbid"}

class TaskOut(BaseModel):
    id: int
    title : str
    done: bool


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    for t in tasks:
        if t["id"] == task_id:
            return t
    raise HTTPException(status_code=404, detail="Task not found")

@app.get("/tasks")
def list_tasks(done: bool = None):
    if done is not None:
        return [t for t in tasks if t["done"] == done]
    return tasks 

@app.post("/tasks")
def create_task(task: Task):
    global next_id
    new_task = {"id": next_id, "title": task.title, "done": task.done}
    tasks.append(new_task)
    next_id += 1
    return new_task

@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: Task):
    for t in tasks:
        if t["id"] == task_id:
            t["title"] = task.title
            t["done"] = task.done
            return t
    raise HTTPException(status_code = 404, detail= "Task not found")


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    for t in tasks:
        if t["id"] == task_id:
            tasks.remove(t)
            return {"message": "Deleted"}
    raise HTTPException(status_code = 404, detail="Task not found")
    