import os
import logging
from typing import List, Optional
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables explicitly
load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env")

# Logging configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class Settings:
    # Groq API Configuration
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    
    # Qdrant Configuration
    qdrant_url: str = os.getenv("QDRANT_URL", "")
    qdrant_api_key: str = os.getenv("QDRANT_API_KEY", "")
    qdrant_collection_name: str = os.getenv("QDRANT_COLLECTION_NAME", "book")
    
    # FastAPI Configuration
    fastapi_host: str = os.getenv("FASTAPI_HOST", "0.0.0.0")
    fastapi_port: int = int(os.getenv("FASTAPI_PORT", "8000"))
    
    # Paths
    docs_path: str = os.getenv("DOCS_PATH", "../docs-site/docs")
    
    # Embedding Configuration
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    max_tokens_per_chunk: int = int(os.getenv("MAX_TOKENS_PER_CHUNK", "500"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "50"))
    
    # RAG Configuration
    max_retrieved_chunks: int = int(os.getenv("MAX_RETRIEVED_CHUNKS", "5"))
    similarity_threshold: float = float(os.getenv("SIMILARITY_THRESHOLD", "0.3"))
    
    def validate(self) -> bool:
        """Validate that required settings are present"""
        if not self.groq_api_key:
            logger.error("GROQ_API_KEY is required")
            return False
        
        if not self.qdrant_url:
            logger.error("QDRANT_URL is required")
            return False
            
        if not self.qdrant_api_key:
            logger.error("QDRANT_API_KEY is required")
            return False
        
        # Only validate docs path if it's needed (skip on Heroku if not indexing)
        # This allows the API to start even if docs path doesn't exist
        if os.path.exists(self.docs_path):
            logger.info(f"Docs path exists: {self.docs_path}")
        else:
            logger.warning(f"Docs path does not exist: {self.docs_path} (indexing will not be available)")
            
        return True

# Global settings instance
settings = Settings()

# Validate settings on import
if not settings.validate():
    raise ValueError("Invalid configuration. Please check your environment variables.")