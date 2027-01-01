from fastapi import FastAPI,HTTPException,Depends
from pydantic import BaseModel
from uuid import UUID,uuid4
import os
from dotenv import load_dotenv
from sqlmodel import create_engine,Field,SQLModel,Session,select
from sqlalchemy import text

app = FastAPI()

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL is None:
    raise ValueError("DATABASE_URL is not found in .env file")

engine = create_engine(DATABASE_URL)

todos = []

class TodoCreate(BaseModel):
    title : str
    description : str | None = None
    completed: bool = False

class Todo(SQLModel,table=True):
    id: UUID = Field(default_factory=uuid4,primary_key=True)
    title: str = Field(max_length=200)
    description: str | None = None
    completed: bool = Field(default=False)

SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

@app.post("/todos/")

async def create_todo(todocreate : TodoCreate,session:Session = Depends(get_session)):
    new_todo = Todo(**todocreate.model_dump())
    session.add(new_todo)
    session.commit()
    session.refresh(new_todo)
    return new_todo

@app.get("/todos/")

async def display_todo(session:Session = Depends(get_session)):
    result = session.exec(select(Todo))
    return result.all()

@app.get("/todos/{todo_id}")

async def display_specific_todo(todo_id:UUID,session:Session = Depends(get_session)):
    result = session.exec(select(Todo).where(Todo.id == todo_id))
    todo = result.first()
    if todo is None:
        raise HTTPException(status_code=404,detail="Todo not found")

    return todo

@app.put("/todos/{todo_id}")

async def update_todo(todo_id:UUID,updated_data: TodoCreate):

    for todo in todos:
        if todo.id == todo_id:
            todo.title = updated_data.title
            todo.description = updated_data.description
            todo.completed = updated_data.completed
    raise HTTPException(status_code=404,detail="Todo not found")

@app.delete("/todos/{todo_id}")

async def delete_todo(todo_id:UUID):
    for todo in todos:
        if todo.id==todo_id:
            todos.remove(todo)
            return {"message":"Todo Deleted Successfully"}

    raise HTTPException(status_code=404,detail="Todo not found")



