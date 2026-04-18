from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import users, teams, tasks, comments, notifications

app = FastAPI(title="Task Management API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🔹 Include routers
app.include_router(users.router)
app.include_router(teams.router)
app.include_router(tasks.router)
app.include_router(comments.router)
app.include_router(notifications.router)

# 🔹 Create tables
Base.metadata.create_all(bind=engine)


# 🔹 Root route
@app.get("/")
def root():
    return {"message": "Task system running"}
