"""
RAG Chatbot for Physical AI & Humanoid Robotics Textbook
FastAPI backend application
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from contextlib import asynccontextmanager
import logging
import uvicorn
import sys
import os

# Ensure the backend directory is in the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.config import settings
from app.rag_system import RAGSystem
from app.vector_store import VectorStore
from app.document_processor import DocumentProcessor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables
rag_system = None
vector_store = None
document_processor = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global rag_system, vector_store, document_processor
    logger.info("Starting RAG Chatbot API...")
    try:
        rag_system = RAGSystem()
        vector_store = rag_system.vector_store
        document_processor = DocumentProcessor(
            max_tokens_per_chunk=settings.max_tokens_per_chunk,
            chunk_overlap=settings.chunk_overlap
        )
        vector_store.create_collection()
        logger.info("RAG Chatbot API started successfully")
    except Exception as e:
        logger.error(f"Failed to start: {e}")
        raise
    yield
    logger.info("Shutting down...")

# Initialize FastAPI app
app = FastAPI(
    title="RAG Chatbot API",
    description="RAG-based chatbot for Physical AI & Humanoid Robotics textbook",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class ChatQuestion(BaseModel):
    question: str

class ChatResponse(BaseModel):
    answer: str
    sources: List[Dict[str, str]]
    context_count: int

class IndexStatus(BaseModel):
    status: str
    message: str
    document_count: Optional[int] = None
    chunk_count: Optional[int] = None



@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "RAG Chatbot API for Physical AI & Humanoid Robotics",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Check if vector store is accessible
        info = vector_store.get_collection_info()
        return {
            "status": "healthy",
            "qdrant_connected": True,
            "collection_info": info
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "qdrant_connected": False,
            "error": str(e)
        }

@app.post("/chat", response_model=ChatResponse)
async def chat(message: ChatQuestion):
    """Main chat endpoint for RAG-based question answering"""
    try:
        if not rag_system:
            raise HTTPException(status_code=503, detail="RAG system not initialized")
        # Log the received question
        logger.info(f"Received question: {message.question}")

        if not message.question or not message.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")

        # Process the query through RAG system
        result = rag_system.search_and_answer(message.question)

        return ChatResponse(**result)

    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/index", response_model=IndexStatus)
async def index_documents(background_tasks: BackgroundTasks):
    """Index documents from the Docusaurus docs folder"""
    try:
        if not document_processor or not vector_store:
            raise HTTPException(status_code=503, detail="System not initialized")
        
        # Run indexing in background
        background_tasks.add_task(run_indexing)
        
        return IndexStatus(
            status="started",
            message="Document indexing started in background"
        )
        
    except Exception as e:
        logger.error(f"Error starting indexing: {e}")
        raise HTTPException(status_code=500, detail="Failed to start indexing")

@app.get("/index/status", response_model=IndexStatus)
async def get_index_status():
    """Get indexing status"""
    try:
        if not vector_store:
            raise HTTPException(status_code=503, detail="Vector store not initialized")
        
        info = vector_store.get_collection_info()
        
        return IndexStatus(
            status="completed",
            message="Index information retrieved",
            chunk_count=info.get("points_count", 0)
        )
        
    except Exception as e:
        logger.error(f"Error getting index status: {e}")
        return IndexStatus(
            status="error",
            message=f"Error getting index status: {str(e)}"
        )

@app.delete("/index")
async def clear_index():
    """Clear the document index"""
    try:
        if not vector_store:
            raise HTTPException(status_code=503, detail="Vector store not initialized")
        
        vector_store.clear_collection()
        vector_store.create_collection()  # Recreate empty collection
        
        return {"status": "success", "message": "Index cleared successfully"}
        
    except Exception as e:
        logger.error(f"Error clearing index: {e}")
        raise HTTPException(status_code=500, detail="Failed to clear index")

async def run_indexing():
    """Background task to run document indexing"""
    try:
        logger.info("Starting document indexing...")
        
        # Load documents
        documents = document_processor.load_markdown_files(settings.docs_path)
        logger.info(f"Loaded {len(documents)} documents")
        
        # Chunk documents
        chunks = document_processor.chunk_documents(documents)
        logger.info(f"Created {len(chunks)} chunks")
        
        # Add to vector store
        success = vector_store.add_chunks(chunks)
        
        if success:
            logger.info("Document indexing completed successfully")
        else:
            logger.error("Document indexing failed")
            
    except Exception as e:
        logger.error(f"Error during indexing: {e}")

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host=settings.fastapi_host,
        port=settings.fastapi_port
    )