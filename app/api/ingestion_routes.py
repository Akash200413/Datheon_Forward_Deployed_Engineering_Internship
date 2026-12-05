
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, UploadFile, File, Form, HTTPException

from app.ingestion.pipeline import DocumentIngestionPipeline


router = APIRouter(
    prefix="/documents",
    tags=["Document Ingestion"]
)

ingestion_pipeline = DocumentIngestionPipeline()

UPLOAD_DIR = Path("data/uploads")

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".txt",
    ".csv",
    ".md",
    ".markdown"
}


def validate_file(filename):
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format: {extension}"
        )


@router.post("/ingest")
async def ingest_single_document(
    file: UploadFile = File(...),
    department: str = Form("General"),
    access_tier: str = Form("Internal"),
    document_date: str = Form(None)
):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required"
        )

    filename = Path(file.filename).name
    validate_file(filename)

    temp_dir = UPLOAD_DIR / uuid4().hex
    temp_dir.mkdir(parents=True, exist_ok=True)

    temp_path = temp_dir / filename

    try:
        content = await file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty"
            )

        temp_path.write_bytes(content)

        result = ingestion_pipeline.ingest_document(
            file_path=temp_path,
            department=department,
            access_tier=access_tier,
            document_date=document_date
        )

        return result

    finally:
        await file.close()

        if temp_path.exists():
            temp_path.unlink()

        if temp_dir.exists():
            temp_dir.rmdir()


@router.post("/ingest/batch")
async def ingest_multiple_documents(
    files: list[UploadFile] = File(...),
    department: str = Form("General"),
    access_tier: str = Form("Internal"),
    document_date: str = Form(None)
):
    if not files:
        raise HTTPException(
            status_code=400,
            detail="At least one document is required"
        )

    temp_paths = []
    temp_dirs = []

    try:
        for file in files:

            if not file.filename:
                raise HTTPException(
                    status_code=400,
                    detail="Every uploaded file must have a filename"
                )

            filename = Path(file.filename).name
            validate_file(filename)

            content = await file.read()

            if not content:
                raise HTTPException(
                    status_code=400,
                    detail=f"{filename} is empty"
                )

            temp_dir = UPLOAD_DIR / uuid4().hex
            temp_dir.mkdir(parents=True, exist_ok=True)

            temp_path = temp_dir / filename
            temp_path.write_bytes(content)

            temp_paths.append(temp_path)
            temp_dirs.append(temp_dir)

        result = ingestion_pipeline.ingest_batch(
            file_paths=temp_paths,
            department=department,
            access_tier=access_tier,
            document_date=document_date
        )

        return result

    finally:
        for file in files:
            await file.close()

        for path in temp_paths:
            if path.exists():
                path.unlink()

        for directory in temp_dirs:
            if directory.exists():
                directory.rmdir()
