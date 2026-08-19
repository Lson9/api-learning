from fastapi import FastAPI 

app = FastAPI()

@app.get("/")
def reaad_root():
    return {"message": "Hellos, API world!"}

@app.get("/about")
def about():
    return {"app": "Hello API", "version": "1.0", "author": "you"}
