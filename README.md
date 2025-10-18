# insurance-chatbot-backend

Executive summary

The backend is a lightweight FastAPI service that provides document upload and listing endpoints. It stores files on the local filesystem under `backend/uploads/` and keeps a JSON metadata manifest at `backend/uploads/metadata.json`.

## Architecture overview

- Service: FastAPI application exposing REST endpoints for document management.
- Persistence: Files are stored on disk; metadata persisted as JSON manifest.
- Interaction: Designed to be called by the Next.js frontend or any HTTP client.

### Technology stack

- Python 3.14+
- FastAPI
- Pydantic v2 (pydantic-settings for configuration)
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

The service uses `pydantic-settings` and loads variables from a `.env` file when present. Relevant settings (see `backend/config.py`):

- APP_NAME (app_name)
- APP_VERSION (app_version)
- DEBUG (debug)
- CORS_ORIGINS (cors_origins)
- UPLOAD_DIR (upload_dir)
- MAX_FILE_SIZE (max_file_size) — default 50MB
- ALLOWED_EXTENSIONS (allowed_extensions)

Example `.env` (optional):

```ini
# .env example
DEBUG=true
APP_NAME=Document Management API
UPLOAD_DIR=uploads
MAX_FILE_SIZE=52428800
```

## Mermaid flow (component)

```mermaid
flowchart LR
	A[Client / Frontend] -->|POST /api/documents/upload| B[FastAPI Upload Endpoint]
	B --> C[DocumentService]
	C --> D[uploads/files]
	C --> E[uploads/metadata.json]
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

**Components Affected**: backend
**Summary**: Initial documentation expansion for the backend component, including API reference and configuration details.

---

## Troubleshooting

- Ensure `backend/uploads/` is writable by the process. `config.py` will create it if missing.
- If uploads fail with 413, increase `MAX_FILE_SIZE` in environment or `config.py`.

## Contributing

Please open PRs and update the Change History section for non-trivial changes.
