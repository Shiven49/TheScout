from fastapi import FastAPI

from app.api import router

app = FastAPI(title="The Scout — ML Inference Service", version="0.1.0")
app.include_router(router, prefix="/api/v1")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
