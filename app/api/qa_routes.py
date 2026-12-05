
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.generation.qa_pipeline import QuestionAnsweringPipeline
from app.retrieval.retriever import Retriever


router = APIRouter()

qa_pipeline = QuestionAnsweringPipeline()
retriever = Retriever()


class QuestionRequest(BaseModel):
    question: str


class SearchRequest(BaseModel):
    query: str = Field(min_length=1)
    department: str | None = None
    access_tier: str | None = None
    top_k: int = Field(default=3, ge=1, le=20)


@router.post("/ask")
def ask_question(request: QuestionRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        result = qa_pipeline.ask(request.question)
        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.post("/search")
def search_documents(request: SearchRequest):

    if not request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty"
        )

    try:
        results = retriever.retrieve(
            query=request.query,
            top_k=request.top_k,
            department=request.department,
            access_tier=request.access_tier
        )

        return {
            "query": request.query,
            "filters": {
                "department": request.department,
                "access_tier": request.access_tier
            },
            "results": results
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
