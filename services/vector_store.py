import logging
import chromadb
from config import settings

logger = logging.getLogger(__name__)


class VectorStoreManager:
    """Manages ChromaDB vector database (works on all platforms)"""
    
    def __init__(self):
        self.client = None
        self.collection = None
        self.collection_name = settings.vector_collection or "documents"
    
    def connect(self):
        """Initialize ChromaDB connection"""
        try:
            self.client = chromadb.PersistentClient(
                path=str(settings.chromadb_path)
            )
            
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            
            logger.info(f"Connected to ChromaDB successfully at {settings.chromadb_path}")
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            logger.warning("Vector storage features will be disabled")
    
    def insert_embeddings(self, data: list[dict]):
        """Insert embeddings with metadata"""
        if not self.collection:
            logger.warning("ChromaDB collection not initialized, skipping insert")
            return
        
        try:
            ids = [item["id"] for item in data]
            embeddings = [item["embedding"] for item in data]
            documents = [item["text"] for item in data]
            metadatas = [
                {
                    "doc_id": item["doc_id"],
                    "filename": item["filename"],
                    "chunk_index": item["chunk_index"],
                    "total_chunks": item["total_chunks"],
                }
                for item in data
            ]
            
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas
            )
            
            logger.info(f"Inserted {len(data)} embeddings into ChromaDB")
        except Exception as e:
            logger.error(f"Error inserting embeddings: {e}")
            raise
    
    def close(self):
        """Close ChromaDB connection"""
        if self.client:
            logger.info("Closing ChromaDB connection")


vector_store = VectorStoreManager()