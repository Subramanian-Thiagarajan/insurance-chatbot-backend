# Insurance Chatbot Backend

## Executive Summary

The backend is a FastAPI service that provides comprehensive document management with advanced processing capabilities. It features document uploading, vector embedding generation using sentence transformers, and efficient storage using both filesystem and ChromaDB for vector search capabilities.

## Architecture Overview

- **Service**: FastAPI application with REST endpoints for document management and search
- **Persistence**:
  - Files stored in structured storage (`storage/uploads/`)
  - Vector embeddings stored in ChromaDB (`storage/chromadb/`)
  - Metadata maintained in JSON manifest
- **Processing**:
  - Document chunking with configurable size and overlap
  - Embedding generation using sentence transformers
  - Vector similarity search via ChromaDB
- **Interaction**:
  - RESTful API for frontend and other clients
  - Asynchronous document processing
  - Configurable CORS for web clients

### Technology Stack

- Python 3.13+
- FastAPI with Pydantic v2
- sentence-transformers (all-MiniLM-L6-v2 model)
- ChromaDB for vector storage
- Uvicorn as ASGI server

## API Endpoints

- POST /api/documents/upload

  - Description: Upload a document file
  - Request: multipart/form-data with `file` field
  - Success: 201 Created with JSON body matching `DocumentUploadResponse`
  - Errors: 400 for bad request, 413 for payload too large

- GET /api/documents

  - Description: List documents with pagination
  - Query params: `page` (default 1), `page_size` (default 20)
  - Success: 200 with `DocumentListResponse`

- GET /health
  - Description: Health check endpoint

## Response Schemas (summary)

- DocumentUploadResponse / DocumentListItem
  - id: str
  - filename: str
  - size: int (bytes)
  - content_type: str
  - upload_date: datetime
  - path: str (only on upload response)

## Configuration / Environment

The service uses `pydantic-settings` and loads variables from a `.env` file. Key settings (see `config.py`):

### API Configuration

- APP_NAME (app_name)
- APP_VERSION (app_version)
- DEBUG (debug)
- CORS_ORIGINS (cors_origins)

### File Upload Settings

- UPLOAD_DIR (upload_dir)
- MARKDOWN_DIR (markdown_dir)
- MAX_FILE_SIZE (max_file_size) — default 50MB
- ALLOWED_EXTENSIONS (allowed_extensions)
- DOCLING_THRESHOLD (docling_threshold)

### Embedding Configuration

- EMBEDDING_MODEL (embedding_model)
- CHUNK_SIZE (chunk_size)
- CHUNK_OVERLAP (chunk_overlap)
- CHROMADB_PATH (chromadb_path)
- VECTOR_COLLECTION (vector_collection)

Example `.env`:

```ini
DEBUG=true
APP_NAME=Document Management API
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
```

## Service Interaction Diagrams

### Document Upload and Processing Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API Layer
    participant DS as Document Service
    participant DP as Document Processor
    participant VS as Vector Store
    participant FS as File Storage

    C->>+A: POST /api/documents/upload
    A->>+DS: Process Document
    DS->>FS: Save Original File
    FS-->>DS: File Saved
    DS->>+DP: Process Document

    par Document Processing
        DP->>DP: Extract Text
        DP->>DP: Generate Chunks
        loop For Each Chunk
            DP->>DP: Generate Embedding
        end
    end

    DP->>VS: Store Embeddings
    VS-->>DP: Embeddings Stored
    DP-->>-DS: Processing Complete
    DS-->>-A: Document Metadata
    A-->>-C: 201 Created
```

### Document Search Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API Layer
    participant DS as Document Service
    participant VS as Vector Store
    participant FS as File Storage

    C->>+A: GET /api/documents/search
    A->>+DS: Search Query
    DS->>VS: Query Embeddings
    VS-->>DS: Similar Chunks

    loop For Each Result
        DS->>FS: Get Document Context
        FS-->>DS: Document Content
    end

    DS-->>-A: Search Results
    A-->>-C: 200 OK
```

## Example usage

Upload with curl:

```bash
curl -F "file=@./policy.pdf" http://localhost:8000/api/documents/upload
```

List documents:

```bash
curl "http://localhost:8000/api/documents?page=1&page_size=10"
```

## Change History

### 2025-10-18 - v0.1.0 - FEATURE

**Components Affected**: backend/services
**Summary**: Implemented vector storage and document processing pipeline
**Details**:

- Added ChromaDB integration for vector storage
- Implemented document chunking with configurable settings
- Added sentence transformer embeddings
- Enhanced file storage structure
- Added background processing capabilities

---

## Troubleshooting

- Ensure all storage directories are writable (`uploads/`, `chromadb/`)
- Verify ChromaDB connection in logs
- Check embeddings model availability
- Monitor chunk size for memory usage
- For upload failures:
  - Check file size limits
  - Verify allowed extensions
  - Check disk space
  - Monitor memory usage during processing

## Contributing

Please open PRs and update the Change History section for non-trivial changes.
