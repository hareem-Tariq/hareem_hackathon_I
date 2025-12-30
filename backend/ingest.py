#!/usr/bin/env python3
"""
Document Ingestion Script for RAG Chatbot
Processes Docusaurus markdown files and stores them in Qdrant vector database
Uses local sentence-transformers for embeddings (no API quotas)
"""

import asyncio
import logging
import sys
import os
from pathlib import Path

# Add the app directory to the path
sys.path.append(str(Path(__file__).parent))

from app.config import settings
from app.document_processor import DocumentProcessor
from app.vector_store import VectorStore

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def find_docs_path():
    """Find the correct docs path"""
    current_dir = Path(__file__).parent
    possible_paths = [
        current_dir / "data" / "docs",
        current_dir / ".." / "docs-site" / "docs",
        current_dir / "docs",
        Path(settings.docs_path)
    ]
    
    for path in possible_paths:
        if path.exists() and path.is_dir():
            logger.info(f"Found docs directory: {path}")
            return str(path.resolve())
    
    logger.error(f"Could not find docs directory. Searched: {[str(p) for p in possible_paths]}")
    return None

async def main():
    """Main ingestion function"""
    try:
        logger.info("Starting document ingestion process...")
        logger.info(f"Using embedding model: {settings.embedding_model}")
        
        # Find docs path
        docs_path = find_docs_path()
        if not docs_path:
            logger.error("No docs directory found. Please create a 'data/docs' folder or place docs in '../docs-site/docs'")
            return False
        
        # Validate Qdrant configuration
        if not settings.qdrant_url or not settings.qdrant_api_key:
            logger.error("QDRANT_URL and QDRANT_API_KEY must be set in environment variables")
            return False
        
        # Initialize components
        logger.info("Initializing document processor...")
        document_processor = DocumentProcessor(
            max_tokens_per_chunk=settings.max_tokens_per_chunk,
            chunk_overlap=settings.chunk_overlap
        )
        
        logger.info("Initializing vector store...")
        vector_store = VectorStore()
        
        # Create collection
        logger.info("Creating/verifying Qdrant collection...")
        vector_store.create_collection()
        
        # Load documents
        logger.info(f"Loading documents from: {docs_path}")
        documents = document_processor.load_markdown_files(docs_path)
        
        if not documents:
            logger.error(f"No markdown documents found in {docs_path}")
            logger.info("Please ensure your docs directory contains .md files")
            return False
        
        logger.info(f"Loaded {len(documents)} documents")
        
        # Chunk documents
        logger.info("Chunking documents...")
        chunks = document_processor.chunk_documents(documents)
        
        if not chunks:
            logger.error("No chunks created from documents")
            return False
            
        logger.info(f"Created {len(chunks)} chunks")
        
        # Clear existing data and recreate collection (for clean ingestion)
        logger.info("Clearing existing index and recreating collection...")
        try:
            vector_store.clear_collection()
        except:
            pass  # Collection might not exist
        vector_store.create_collection()
        
        # Add chunks to vector store with progress tracking
        logger.info("Adding chunks to vector store...")
        logger.info("This may take a few minutes for local embedding generation...")
        
        success = vector_store.add_chunks(chunks)
        
        if success:
            logger.info("✅ Document ingestion completed successfully!")
            
            # Show collection info
            try:
                info = vector_store.get_collection_info()
                logger.info(f"Collection info: {info}")
            except Exception as e:
                logger.warning(f"Could not retrieve collection info: {e}")
            
            return True
        else:
            logger.error("❌ Document ingestion failed")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error during ingestion: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False

def run_ingestion():
    """Synchronous wrapper for the async ingestion function"""
    return asyncio.run(main())

if __name__ == "__main__":
    logger.info("=" * 50)
    logger.info("RAG DOCUMENT INGESTION")
    logger.info("Using local embeddings (sentence-transformers)")
    logger.info("=" * 50)
    
    success = run_ingestion()
    
    if success:
        logger.info("✅ Ingestion completed successfully!")
        logger.info("You can now run the chatbot and query your documents")
    else:
        logger.error("❌ Ingestion failed!")
        logger.error("Please check the logs above for details")
    
    sys.exit(0 if success else 1)