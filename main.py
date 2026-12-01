from fastapi import FastAPI
from database import Base, engine
from routers import students

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Student Database CRUD API",
    description="Six-endpoint CRUD service for managing student records.",
    version="1.0.0",
)

app.include_router(students.router)


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok"}