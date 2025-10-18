import logging
import os
from pathlib import Path
from docling.document_converter import DocumentConverter
import pdfplumber
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
from config import settings
from services.vector_store import vector_store

logger = logging.getLogger(__name__)

# Disable symlinks for Windows compatibility
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"


class DocumentProcessor:
    """Handles PDF to Markdown conversion and embedding generation"""
    
    def __init__(self):
        self.docling_converter = DocumentConverter()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
        )
        self.embedding_model = SentenceTransformer(settings.embedding_model)
    
    def _convert_with_pdfplumber(self, file_path: Path) -> str:
        """Fast PDF to text extraction using pdfplumber"""
        try:
            logger.info(f"Using pdfplumber for {file_path.name}")
            markdown_content = []
            
            with pdfplumber.open(file_path) as pdf:
                for i, page in enumerate(pdf.pages, 1):
                    text = page.extract_text()
                    if text:
                        markdown_content.append(f"## Page {i}\n\n{text}\n")
            
            return "\n".join(markdown_content)
        except Exception as e:
            logger.error(f"Error with pdfplumber: {e}")
            raise
    
    def _convert_with_docling(self, file_path: Path) -> str:
        """Advanced PDF conversion using Docling"""
        try:
            logger.info(f"Using Docling for {file_path.name}")
            result = self.docling_converter.convert(str(file_path))
            return result.document.export_to_markdown()
        except Exception as e:
            logger.error(f"Error with Docling: {e}")
            raise
    
    def convert_to_markdown(self, file_path: Path, doc_id: str, file_size: int) -> Path:
        """Convert PDF to Markdown - choose method based on file size"""
        try:
            # Choose converter based on file size
            if file_size < settings.docling_threshold:
                markdown_content = self._convert_with_pdfplumber(file_path)
                logger.info(f"Converted with pdfplumber (fast) - {file_size:,} bytes")
            else:
                markdown_content = self._convert_with_docling(file_path)
                logger.info(f"Converted with Docling (detailed) - {file_size:,} bytes")
            
            markdown_path = settings.markdown_dir / f"{doc_id}.md"
            markdown_path.write_text(markdown_content, encoding="utf-8")
            
            logger.info(f"Markdown saved to {markdown_path}")
            return markdown_path
        except Exception as e:
            logger.error(f"Error converting to markdown: {e}")
            raise
    
    def chunk_and_embed(self, markdown_path: Path, doc_id: str, metadata: dict) -> None:
        """Chunk markdown and create embeddings"""
        try:
            logger.info(f"Processing chunks for {markdown_path.name}")
            markdown_content = markdown_path.read_text(encoding="utf-8")
            
            # Split into chunks
            chunks = self.text_splitter.split_text(markdown_content)
            logger.info(f"Created {len(chunks)} chunks")
            
            if not chunks:
                logger.warning(f"No chunks created for {doc_id}")
                return
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(chunks, show_progress_bar=False)
            
            # Prepare data for ChromaDB
            vector_data = []
            for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                vector_data.append({
                    "id": f"{doc_id}_chunk_{i}",
                    "embedding": embedding.tolist(),
                    "text": chunk,
                    "doc_id": doc_id,
                    "filename": metadata["filename"],
                    "chunk_index": i,
                    "total_chunks": len(chunks),
                })
            
            # Store in ChromaDB
            vector_store.insert_embeddings(vector_data)
            
            logger.info(f"Successfully embedded {len(chunks)} chunks for {doc_id}")
        except Exception as e:
            logger.error(f"Error chunking and embedding: {e}")
            raise
    
    async def process_document(
        self, 
        file_path: Path, 
        doc_id: str, 
        metadata: dict,
        update_callback
    ) -> None:
        """Main processing pipeline"""
        try:
            # Step 1: Convert to Markdown (choose method based on size)
            file_size = metadata.get("size", 0)
            markdown_path = self.convert_to_markdown(file_path, doc_id, file_size)
            
            # Step 2: Chunk and embed in parallel
            self.chunk_and_embed(markdown_path, doc_id, metadata)
            
            # Step 3: Update metadata
            await update_callback(doc_id, is_embedded=True, markdown_path=str(markdown_path))
            
            logger.info(f"Document {doc_id} processing completed")
        except Exception as e:
            logger.error(f"Error processing document {doc_id}: {e}")
            await update_callback(doc_id, is_embedded=False, error=str(e))


document_processor = DocumentProcessor()