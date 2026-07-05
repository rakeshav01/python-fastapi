from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Annotated
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm

from database import Sessionlocal
from models import Users

router = APIRouter(prefix="/auth",tags=["auth"])


bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class CreateUserRequest(BaseModel):
    username: str
    email: str
    first_name: str
    last_name: str
    password: str
    role: str


def get_db():
    db = Sessionlocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]


@router.post("/")
async def create_user(
    create_user_request: CreateUserRequest,
    db: db_dependency
):
    user = Users(
        username=create_user_request.username,
        email=create_user_request.email,
        first_name=create_user_request.first_name,
        last_name=create_user_request.last_name,
        hashed_password=bcrypt_context.hash(create_user_request.password),  # hashing comes later
        is_active=True,
        role=create_user_request.role,
    )


    db.add(user)
    db.commit()



def authenticate_user(username:str,password:str,db):
    user=db.query(Users).filter(Users.username == username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password,user.hashed_password):
        return False
    
@router.post("/token")
async def login_access_token(formdata:Annotated[OAuth2PasswordRequestForm,Depends()],
                             db:db_dependency):
    user=authenticate_user(formdata.username,formdata.password,db)
    if not user:
        return "Failed Authentication"
    return "Successful Authentication"