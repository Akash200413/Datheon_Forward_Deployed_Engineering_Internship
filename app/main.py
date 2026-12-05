
from fastapi import FastAPI

from app.api.qa_routes import router as qa_router
from app.api.ingestion_routes import router as ingestion_router


app = FastAPI(
    title="Datheon FDE Engineering Internship",
    description="AI-powered document processing and question answering system",
    version="1.0.0"
)


# Register API routers
app.include_router(qa_router)
app.include_router(ingestion_router)


@app.get("/")
def home():
    return {
        "status": "success",
        "message": "Datheon FDE Engineering Internship Project is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
