from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field
from uuid import UUID,uuid4

app = FastAPI()

todos = []

class TodoCreate(BaseModel):
    title : str
    description : str | None = None
    completed: bool = False

class Todo(TodoCreate):
    id: UUID = Field(default_factory=uuid4)

@app.post("/todos/")

async def create_todo(todocreate : TodoCreate):
    new_todo = Todo(**todocreate.model_dump())
    todos.append(new_todo)
    return new_todo

@app.get("/todos/")

async def display_todo():
    return todos

@app.get("/todos/{todo_id}")

async def display_specific_todo(todo_id:UUID):
    for todo in todos:
        if todo.id == todo_id:
            return todo
    raise HTTPException(status_code=404,detail="Todo not found")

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