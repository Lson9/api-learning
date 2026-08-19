from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from passlib.context import CryptContext
from jose import jwt, JWTError
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, DeclarativeBase


SQLALCHEMY_DATABASE_URL ="sqlite:///tasks.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

SECRET_KEY = "super-secret-key-change-this-later"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

class Base(DeclarativeBase):
    pass

class UserDB(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True)
    hashed_password = Column(String)


class TaskDB(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    done = Column(Integer, default=0)
    owner_id = Column(Integer)


Base.metadata.create_all(bind=engine)

app = FastAPI()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

class UserCreate(BaseModel):
    username: str
    password: str


class TaskCreate(BaseModel):
    title: str
    done: bool = False

def create_access_token(data: dict):
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str= Depends(oauth2_scheme)):
    try: 
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=404, details= "Invalid token")
        return int(user_id)
    except JWTError:
        raise HTTPException(status_code=401, detail="Not Authorized")


@app.post("/register")
def register(user: UserCreate):
    db = SessionLocal()
    existing = db.query(UserDB).filter(UserDB.username == user.username).first()
    if existing:
        db.close()
        raise HTTPException(status_code=400, detail= "Username taken")
    new_user = UserDB(username=user.username, hashed_password=pwd_context.hash(user.password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    db.close()
    return {"id": new_user.id, "username": new_user.username}

@app.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    db = SessionLocal()
    user = db.query(UserDB).filter(UserDB.username == form.username).first()
    db.close()
    if not user or not pwd_context.verify(form.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Wrong username or password")
    token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}

@app.post("/tasks")
def create_tasktask (task: TaskCreate, user_id: int = Depends(get_current_user)):
    db = SessionLocal()
    new_task = TaskDB(title=task.title, done=task.done, owner_id=user_id)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    db.close()
    return {"id": new_task.id, "title": new_task.title, "done": new_task.done} 

@app.get("/tasks")
def list_tasks(user_id: int = Depends(get_current_user)):
    db = SessionLocal()
    tasks = db.query(TaskDB).filter(TaskDB.owner_id == user_id).all()
    db.close()
    return [{"id": t.id, "title": t.title, "done": t.done} for t in tasks]
