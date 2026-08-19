
from fastapi import FastAPI, HTTPException 

app = FastAPI()

tasks = []
next_id = 1

@app.get("/tasks")
def list_tasks():
    return tasks 

@app.get("/task/{task_id}")
def  get_task(task_id: int):
    for task in tasks: 
        if task["id"] == task_id:
            return task
    raise HTTPException(status_code=404, detail="Task not found")

@app.post("/tasks")
def create_task(title: str):
    global next_id
    task = {"id": next_id, "title": title, "done": False}
    tasks.append(task)
    next_id += 1
    return task

@app.put("/tasks/{task_id}")
def update_task(task_id: int, title: str, done: bool):
    for task in tasks:
        if task["id"] == task_id:
            task["title"] = title
            task["done"] = done
            return task
    raise HTTPException(status_code=404, detail="Task not found")


@app.delete("/task/{task_id}")
def delete_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            return {"message": "Delete"}
    raise HTTPException(status_code=404, detail="Task not found")
    
