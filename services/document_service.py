import json
import uuid
from datetime import datetime
from pathlib import Path
from fastapi import UploadFile, HTTPException, status
from config import settings
from models.schemas import DocumentListItem, DocumentUploadResponse
from services.background_tasks import task_manager


class DocumentService:
    """Service for handling document operations"""
    
    def __init__(self):
        self.upload_dir = settings.upload_dir
        self.metadata_file = self.upload_dir / "metadata.json"
        self._ensure_metadata_file()
    
    def _ensure_metadata_file(self) -> None:
        """Initialize metadata file if it doesn't exist"""
        if not self.metadata_file.exists():
            self.metadata_file.write_text(json.dumps({}))
    
    def _load_metadata(self) -> dict:
        """Load document metadata from file"""
        return json.loads(self.metadata_file.read_text())
    
    def _save_metadata(self, metadata: dict) -> None:
        """Save document metadata to file"""
        self.metadata_file.write_text(json.dumps(metadata, indent=2, default=str))
    
    async def update_document_metadata(
        self, 
        doc_id: str, 
        is_embedded: bool = None,
        markdown_path: str = None,
        error: str = None
    ) -> None:
        """Update document metadata after processing"""
        metadata = self._load_metadata()
        if doc_id in metadata:
            if is_embedded is not None:
                metadata[doc_id]["is_embedded"] = is_embedded
                metadata[doc_id]["processing_status"] = "completed" if is_embedded else "failed"
            if markdown_path:
                metadata[doc_id]["markdown_path"] = markdown_path
            if error:
                metadata[doc_id]["error"] = error
            self._save_metadata(metadata)
    
    def _validate_file(self, file: UploadFile) -> None:
        """Validate uploaded file"""
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Filename is required"
            )
        
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in settings.allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type not allowed. Allowed: {', '.join(settings.allowed_extensions)}"
            )
    
    async def upload_document(self, file: UploadFile) -> DocumentUploadResponse:
        """Upload and store a document"""
        self._validate_file(file)
        
        # Generate unique ID and filename
        doc_id = str(uuid.uuid4())
        file_ext = Path(file.filename).suffix
        stored_filename = f"{doc_id}{file_ext}"
        file_path = self.upload_dir / stored_filename
        
        # Read and validate file size
        content = await file.read()
        file_size = len(content)
        
        if file_size > settings.max_file_size:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File too large ({file_size:,} bytes). Max size: {settings.max_file_size:,} bytes"
            )
        
        # Save file
        file_path.write_bytes(content)
        
        # Save metadata
        upload_date = datetime.now()
        metadata = self._load_metadata()
        metadata[doc_id] = {
            "id": doc_id,
            "filename": file.filename,
            "size": len(content),
            "content_type": file.content_type or "application/octet-stream",
            "path": str(file_path),
            "upload_date": upload_date.isoformat(),
            "is_embedded": False,
            "processing_status": "pending"
        }
        self._save_metadata(metadata)
        
        # Schedule background processing for PDFs
        if file_ext.lower() == ".pdf":
            task_manager.schedule_document_processing(
                file_path,
                doc_id,
                metadata[doc_id],
                self.update_document_metadata
            )
        
        return DocumentUploadResponse(
            id=doc_id,
            filename=file.filename,
            size=len(content),
            content_type=file.content_type or "application/octet-stream",
            path=str(file_path),
            upload_date=upload_date,
            is_embedded=False,
            processing_status="pending" if file_ext.lower() == ".pdf" else "not_applicable"
        )
    
    def list_documents(self, page: int = 1, page_size: int = 20) -> tuple[list[DocumentListItem], int]:
        """List all documents with pagination"""
        metadata = self._load_metadata()
        documents = [
            DocumentListItem(
                id=doc["id"],
                filename=doc["filename"],
                size=doc["size"],
                content_type=doc["content_type"],
                upload_date=datetime.fromisoformat(doc["upload_date"]),
                is_embedded=doc.get("is_embedded", False),
                processing_status=doc.get("processing_status", "pending")
            )
            for doc in metadata.values()
        ]
        
        # Sort by upload date (newest first)
        documents.sort(key=lambda x: x.upload_date, reverse=True)
        
        # Pagination
        start = (page - 1) * page_size
        end = start + page_size
        
        return documents[start:end], len(documents)


document_service = DocumentService()