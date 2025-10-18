from datetime import datetime
from pydantic import BaseModel, Field, field_validator


class DocumentMetadata(BaseModel):
    """Base document metadata"""
    filename: str
    size: int = Field(gt=0, description="File size in bytes")
    content_type: str
    
    @field_validator("filename")
    @classmethod
    def validate_filename(cls, v: str) -> str:
        if not v or v.strip() == "":
            raise ValueError("Filename cannot be empty")
        return v.strip()


class DocumentUploadResponse(DocumentMetadata):
    """Response model for document upload"""
    id: str
    upload_date: datetime
    path: str
    is_embedded: bool = False
    processing_status: str = "pending"
    
    model_config = {"from_attributes": True}


class DocumentListItem(DocumentMetadata):
    """Document item in list response"""
    id: str
    upload_date: datetime
    is_embedded: bool = False
    processing_status: str = "pending"
    
    model_config = {"from_attributes": True}


class DocumentListResponse(BaseModel):
    """Response model for document listing"""
    documents: list[DocumentListItem]
    total: int
    page: int = Field(ge=1)
    page_size: int = Field(ge=1, le=100)


class ErrorResponse(BaseModel):
    """Standard error response"""
    detail: str
    error_code: str | None = None