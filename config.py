from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # API Configuration
    app_name: str = "Document Management API"
    app_version: str = "0.1.0"
    debug: bool = False
    
    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # File Upload
    upload_dir: Path = Path("storage/uploads")
    markdown_dir: Path = Path("storage/uploads/markdown")
    max_file_size: int = 50 * 1024 * 1024  # 50MB
    allowed_extensions: set[str] = {".pdf", ".doc", ".docx", ".txt", ".md"}
    docling_threshold: int = 50 * 1024 * 1024  # 50MB - use docling for files larger than this
    
    # Embeddings
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    chunk_size: int = 1000
    chunk_overlap: int = 200
    chromadb_path: Path = Path("storage/chromadb")
    vector_collection: str = "documents"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )


settings = Settings()

# Ensure directories exist
settings.upload_dir.mkdir(parents=True, exist_ok=True)
settings.markdown_dir.mkdir(parents=True, exist_ok=True)
settings.chromadb_path.mkdir(parents=True, exist_ok=True)