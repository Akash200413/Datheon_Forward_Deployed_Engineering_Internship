# LegacyLens
### Datheon FDE Engineering Internship

## Project Title

Client Legacy Data Ingestion & Vector ETL Pipeline

## Project Overview

This project implements a document ingestion and vector ETL pipeline designed to process legacy corporate documents and make their content searchable through semantic search.

The system extracts text from multiple document formats, divides the content into smaller chunks, generates vector embeddings, and stores them in ChromaDB for efficient similarity-based retrieval.

It also supports batch document ingestion and metadata-based filtering to organize and retrieve relevant information.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.12 | Core programming language |
| FastAPI | Backend API development |
| Sentence Transformers | Text embedding generation |
| all-MiniLM-L6-v2 | Embedding model |
| ChromaDB | Vector database |
| Python CSV module | CSV data processing |
| PyPDF | PDF text extraction |
| Python-docx | DOCX document extraction |
| Docker | Containerization |
| Uvicorn | ASGI application server |

## System Architecture

The application follows a modular architecture with separate components for document ingestion, embedding generation, vector storage, retrieval, and API communication.

### Processing Workflow

1. **Document Upload:** Users upload supported documents through FastAPI endpoints.
2. **Text Extraction:** The document loader extracts text from uploaded files.
3. **Text Chunking:** Extracted content is divided into smaller chunks while preserving sentence context.
4. **Embedding Generation:** Sentence Transformers converts each chunk into a numerical vector.
5. **Vector Storage:** ChromaDB stores document chunks, embeddings, and metadata.
6. **Semantic Retrieval:** User queries are converted into embeddings and matched against stored vectors.
7. **Metadata Filtering:** Search results can be filtered using department and access tier.
8. **API Response:** Relevant search results are returned through FastAPI.

### Architecture Diagram

```text

                  CLIENT DOCUMENTS
             (PDF / CSV / MD / TXT / DOCX)
                         |
                         v
                  FastAPI Backend
                         |
             +-----------+-----------+
             |                       |
             v                       v
       Single Ingestion         Batch Ingestion
             |                       |
             +-----------+-----------+
                         |
                         v
                  Document Loader
                         |
                         v
                Semantic Chunker
              (Embedding Similarity)
                         |
                         v
                 Embedding Model
                 all-MiniLM-L6-v2
                         |
                         v
                     ChromaDB
                 (Cosine Similarity)
                         |
             +-----------+-----------+
             |                       |
             v                       v
       Semantic Retrieval      Metadata Filtering
             |                 (Department,
             |                  Access Tier)
             +-----------+-----------+
                         |
                         v
                  Search Results

             BENCHMARKING MODULE
          (Ingestion + Retrieval Latency)
                         |
                         v
              benchmark_report.json

```

## Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Backend Framework | FastAPI |
| API Documentation | Swagger UI (OpenAPI) |
| Embedding Model | Sentence Transformers |
| Pre-trained Model | all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| Similarity Metric | Cosine Similarity |
| PDF Processing | PyPDF |
| Word Document Processing | python-docx |
| Data Processing | Python CSV Module |
| Containerization | Docker |
| Container Orchestration | Docker Compose |
| Testing Framework | Pytest |
| Version Control | Git and GitHub |


## Supported Document Formats

The system supports the following formats:

- PDF (.pdf)
- Word Documents (.docx)
- Text Files (.txt)
- CSV Files (.csv)
- Markdown Files (.md, .markdown)

## Metadata Management

Each document chunk stores the following metadata:

| Metadata Field | Description |
|---|---|
| filename | Original document filename |
| department | Document department |
| access_tier | Document access classification |
| date | Document ingestion date or supplied date |
| ingestion_id | Unique identifier for each document ingestion |


## Vector Database

ChromaDB is used for persistent vector storage and similarity search.

### Features

- Cosine distance configuration (`hnsw:space: cosine`).
- Vector embedding storage using all-MiniLM-L6-v2.
- Semantic similarity search.
- Metadata filtering by department and access tier.
- Persistent database storage.
- Unique IDs for each document ingestion.
- Upsert-based vector record storage using unique ingestion identifiers.
## API Endpoints

The application provides REST API endpoints through FastAPI.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Checks whether the application is running |
| GET | `/health` | Checks application health |
| GET | `/docs` | Opens interactive Swagger API documentation |
| POST | `/documents/ingest` | Uploads and ingests a single document |
| POST | `/documents/ingest/batch` | Uploads and ingests multiple documents |
| POST | `/search` | Performs semantic search with department and access tier filters |
| POST | `/ask` | Retrieves relevant document content for a question |


### API Documentation

Interactive API documentation is available through Swagger UI:

`http://127.0.0.1:8000/docs`

## API Usage Examples

### 1. Upload a Document

**Endpoint:** `POST /documents/ingest`

Upload a document with metadata using Swagger UI or an API client.

Supported metadata fields:

- `department`
- `access_tier`
- `document_date`

### 2. Perform Semantic Search

**Endpoint:** `POST /search`

Example request:

```json
{
  "query": "What are the company policies?",
  "department": "Engineering",
  "access_tier": "Internal",
  "top_k": 3
}
```

### 3. Batch Document Ingestion

**Endpoint:** `POST /documents/ingest/batch`

Upload multiple documents in a single request using Swagger UI.

Supported form fields:

- `files` — Multiple document files
- `department` — Department name
- `access_tier` — Document access classification
- `document_date` — Optional document date

### 4. Ask Questions About Documents

**Endpoint:** `POST /ask`

Example request:

```json
{
    "question": "What information is available about the Engineering department?"
}
```

The endpoint retrieves relevant document content and returns it as the answer context.



## Performance Benchmarking

The project includes an ingestion and retrieval benchmarking module to evaluate document processing and semantic search performance.

### Ingestion Benchmark

- Total documents processed: 3
- Successfully ingested: 3
- Failed documents: 0
- Total chunks generated: 9
- Total ingestion time: 0.3821 seconds
- Average ingestion time per document: 0.1274 seconds

### Retrieval Benchmark

- Query: "What is the Datheon project?"
- Iterations: 5
- Average retrieval time: 0.0209 seconds
- Minimum retrieval time: 0.0130 seconds
- Maximum retrieval time: 0.0331 seconds

### Benchmark Configuration

- Embedding Model: all-MiniLM-L6-v2
- Vector Database: ChromaDB
- Distance Metric: Cosine Similarity
- Chunk Size: 1000 characters
- Chunk Overlap: 200 characters
- Semantic Similarity Threshold: 0.55

Benchmark results are automatically saved to `reports/benchmark_report.json`.


## Running the Project Locally

### Prerequisites

- Python 3.12
- Git
- Docker Desktop (optional, for containerized deployment)

### 1. Clone the Repository

```bash

git clone https://github.com/Akash200413/Datheon_Forward_Deployed_Engineering_Internship.git
cd Datheon_Forward_Deployed_Engineering_Internship
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Start the FastAPI Server

```bash
uvicorn app.main:app --reload
```

### 6. Open the API Documentation

`http://127.0.0.1:8000/docs`

### 7. Run the Benchmark

```bash
python -m app.benchmark
```

## Running with Docker

Docker is used to containerize the application and provide a consistent runtime environment.

### Prerequisites

- Docker Desktop
- Docker Compose

### 1. Build the Docker Image

```bash
docker compose build
```

### 2. Start the Application

```bash
docker compose up -d
```

### 3. Check Container Status

```bash
docker compose ps
```

### 4. View Application Logs

```bash
docker compose logs -f
```

### 5. Stop the Application

```bash
docker compose down
```

Once the container is running, access the API at:

`http://127.0.0.1:8000`

Swagger documentation:

`http://127.0.0.1:8000/docs`

## Key Features

- Support for PDF, DOCX, TXT, CSV, and Markdown documents.
- Automated text extraction.
- Embedding-based semantic text chunking using cosine similarity.
- Text embedding generation using Sentence Transformers.
- Persistent vector storage using ChromaDB.
- Cosine similarity-based semantic search.
- Metadata storage for department, access tier, date, and filename.
- Metadata-based document filtering.
- Single-document ingestion.
- Batch document ingestion.
- REST API integration using FastAPI.
- Docker-based deployment.
- Ingestion and retrieval benchmarking.
- Interactive API testing through Swagger UI.