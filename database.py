from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base


SQLALCHEMY_DATABASE_URL="sqlite:///./todos_app.db"
print(SQLALCHEMY_DATABASE_URL)

engine=create_engine(SQLALCHEMY_DATABASE_URL,connect_args={"check_same_thread": False})

Sessionlocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)

Base = declarative_base()