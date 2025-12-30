# RAG Chatbot Backend

This is the backend API for the RAG-based chatbot that answers questions about the Physical AI & Humanoid Robotics textbook.

## Features

- FastAPI-based REST API
- Qdrant vector database for document storage
- Gemini API for embeddings and text generation
- Strict RAG implementation (no external knowledge)
- Document chunking and processing for Docusaurus markdown files

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Configuration

Copy `.env.example` to `.env` and fill in your configuration:

```bash
cp .env.example .env
```

Required environment variables:
- `GEMINI_API_KEY`: Your Gemini API key from Google AI Studio
- `QDRANT_HOST`: Qdrant host (default: localhost)
- `QDRANT_PORT`: Qdrant port (default: 6333)
- `DOCS_PATH`: Path to Docusaurus docs folder

### 3. Start Qdrant

For local development, run Qdrant using Docker:

```bash
docker run -p 6333:6333 qdrant/qdrant
```

For production, you can use Qdrant Cloud or deploy your own instance.

### 4. Ingest Documents

Run the ingestion script to process and store the Docusaurus markdown files:

```bash
python ingest.py
```

This will:
- Load all markdown files from the docs directory
- Chunk them into smaller pieces
- Create embeddings using Gemini
- Store everything in Qdrant

### 5. Start the API

```bash
python main.py
```

Or with uvicorn:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## API Endpoints

### Chat Endpoint

**POST** `/chat`

Send a question and get an answer based only on the textbook content.

```json
{
    "message": "What is physical AI?"
}
```

Response:
```json
{
    "answer": "Physical AI refers to artificial intelligence systems that...",
    "sources": [
        {
            "file_path": "chapter-01/what-is-physical-ai.md",
            "chapter": "chapter-01",
            "title": "What is Physical AI"
        }
    ],
    "context_count": 3
}
```

### Index Management

- **POST** `/index` - Start document indexing (background task)
- **GET** `/index/status` - Get indexing status
- **DELETE** `/index` - Clear the document index

### Health Check

- **GET** `/health` - Check API and Qdrant connection status
- **GET** `/` - API information

## Architecture

### Components

1. **Document Processor** (`app/document_processor.py`)
   - Loads Docusaurus markdown files
   - Parses frontmatter
   - Chunks content intelligently
   - Preserves metadata

2. **Vector Store** (`app/vector_store.py`)
   - Manages Qdrant connection
   - Creates embeddings using Gemini
   - Stores and retrieves document chunks
   - Handles similarity search

3. **RAG System** (`app/rag_system.py`)
   - Implements the RAG pipeline
   - Strict prompt engineering for no hallucinations
   - Generates answers only from provided context

4. **FastAPI App** (`main.py`)
   - REST API endpoints
   - Request/response handling
   - Background task management

### RAG Pipeline

1. **Query Processing**: Convert user question to embedding
2. **Similarity Search**: Find most relevant document chunks
3. **Context Building**: Compile retrieved chunks into context
4. **Answer Generation**: Use Gemini with strict prompt to generate answer
5. **Response**: Return answer with source attribution

### Strict RAG Implementation

The system is designed to prevent hallucinations:

- **Strict System Prompt**: Forces the model to only use provided context
- **Context-Only Responses**: If no relevant context is found, returns "I don't know based on this book."
- **No External Knowledge**: Model is instructed to ignore its training data
- **Source Attribution**: All answers include source documents

## Deployment

### Hugging Face Spaces

See the deployment guide in the main README for deploying to Hugging Face Spaces.

### Environment Variables for Production

```bash
# Required
GEMINI_API_KEY=your_actual_api_key
QDRANT_URL=https://your-qdrant-cluster.qdrant.io:6333
QDRANT_API_KEY=your_qdrant_api_key

# Optional
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=7860  # Hugging Face Spaces default
DOCS_PATH=./docs-site/docs
```

## Troubleshooting

### Common Issues

1. **Qdrant Connection Error**
   - Check if Qdrant is running
   - Verify host/port configuration
   - Check firewall settings

2. **Gemini API Error**
   - Verify API key is correct
   - Check API quota and billing
   - Ensure proper environment variable setup

3. **Document Loading Error**
   - Check docs path configuration
   - Ensure markdown files exist
   - Verify file permissions

### Logs

The application logs important events:
- Document loading and chunking
- Vector store operations
- API requests and responses
- Errors and exceptions

Monitor logs for troubleshooting and performance insights.