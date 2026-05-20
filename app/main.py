from fastapi import FastAPI
from .database import engine
from . import models
from .routers import auth, applications, ai

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Job Tracker")

app.include_router(auth.router)
app.include_router(applications.router)
app.include_router(ai.router)

@app.get("/")
def root():
    return {"message": "AI Job Tracker API is running"}