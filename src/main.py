from fastapi import FastAPI
from src.db.lifespan import lifespan


app = FastAPI(
    title="LLM Gateway",
    description="A FastAPI application for managing LLMs and their endpoints.",
    version="0.1.0",
    lifespan=lifespan)


@app.get("/")
async def read_root():
    return {"Hello": "World"}


