from fastapi import FastAPI
from app.routers import reports

app = FastAPI(title="Background Tasks API")

app.include_router(reports.router, prefix="/reports", tags=["Reports"])


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok"}