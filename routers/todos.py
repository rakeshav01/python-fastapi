from fastapi import FastAPI, Depends, HTTPException,APIRouter
from typing import Annotated
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

import models
from models import DB
from database import engine, Sessionlocal
from routers import auth,todos

router= APIRouter()


def get_db():
    db = Sessionlocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

@router.get("/")
async def get_all(db: db_dependency):
    return db.query(DB).all()

@router.get("/books/{todo_id}")
async def get_book(todo_id: int, db: db_dependency):
    book = db.query(DB).filter(DB.id == todo_id).first()

    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return book

class todorequest(BaseModel):
    id :int
    author:str=Field(min_length=3,max_length=100)
    description:str
    rating:int
    complete:bool


@router.post("/create-books")
async def create_books(db:db_dependency,todorequest:todorequest):
    new_book=DB(**todorequest.dict())
    
    db.add(new_book)
    db.commit()



@router.put("/update_book/{todo_id}")
async def update_books(
    todo_id: int,
    todorequest: todorequest,
    db: db_dependency
):
    book = db.query(DB).filter(DB.id == todo_id).first()

    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    book.author = todorequest.author
    book.description = todorequest.description
    book.rating = todorequest.rating
    book.complete = todorequest.complete

    db.commit()
    db.refresh(book)

    return book





@router.delete("/todo/{todo_id}", status_code=204)
async def delete_todo(todo_id: int, db: db_dependency):
    todo_model = db.query(DB).filter(DB.id == todo_id).first()

    if todo_model is None:
        raise HTTPException(status_code=404, detail="Todo not found.")

    db.query(DB).filter(DB.id == todo_id).delete()
    db.commit()