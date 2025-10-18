from fastapi import APIRouter, UploadFile, File, Query, status
from models.schemas import DocumentListResponse, DocumentUploadResponse, ErrorResponse
from services.document_service import document_service

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
    }
)
async def upload_document(
    file: UploadFile = File(..., description="Document file to upload")
) -> DocumentUploadResponse:
    """Upload a new document"""
    return await document_service.upload_document(file)


@router.get(
    "",
    response_model=DocumentListResponse,
    responses={
        400: {"model": ErrorResponse},
    }
)
async def list_documents(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page")
) -> DocumentListResponse:
    """List all documents with pagination"""
    documents, total = document_service.list_documents(page, page_size)
    
    return DocumentListResponse(
        documents=documents,
        total=total,
        page=page,
        page_size=page_size
    )