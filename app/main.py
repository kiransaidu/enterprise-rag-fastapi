from fastapi import FastAPI
from app.database import engine, Base
from app.models.user_model import User
from app.routers import auth_router
from app.routers import rag_router

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(rag_router.router)

app.include_router(auth_router.router)

@app.get("/")
def home():
    return {"message": "Enterprise RAG FastAPI Running"}