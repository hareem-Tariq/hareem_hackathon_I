#!/bin/bash

# Hugging Face Spaces Deployment Script

echo "🚀 Starting RAG Chatbot deployment..."

# Check if required environment variables are set
if [ -z "$GEMINI_API_KEY" ]; then
    echo "❌ Error: GEMINI_API_KEY environment variable is required"
    exit 1
fi

# Default environment variables for Hugging Face Spaces
export FASTAPI_HOST=${FASTAPI_HOST:-"0.0.0.0"}
export FASTAPI_PORT=${FASTAPI_PORT:-"7860"}
export QDRANT_HOST=${QDRANT_HOST:-"localhost"}
export QDRANT_PORT=${QDRANT_PORT:-"6333"}
export DOCS_PATH=${DOCS_PATH:-"./docs-site/docs"}

echo "📋 Configuration:"
echo "  FastAPI Host: $FASTAPI_HOST"
echo "  FastAPI Port: $FASTAPI_PORT"
echo "  Qdrant Host: $QDRANT_HOST"
echo "  Docs Path: $DOCS_PATH"

# Check if docs directory exists
if [ ! -d "$DOCS_PATH" ]; then
    echo "❌ Error: Docs directory not found: $DOCS_PATH"
    echo "Please ensure your Docusaurus docs are included in the deployment"
    exit 1
fi

# Start Qdrant in background if running locally
if [ "$QDRANT_HOST" = "localhost" ]; then
    echo "🔧 Starting local Qdrant instance..."
    docker run -d \
        --name qdrant-container \
        -p 6333:6333 \
        -v qdrant_storage:/qdrant/storage \
        qdrant/qdrant 2>/dev/null || echo "Qdrant already running or Docker not available"
    
    # Wait for Qdrant to be ready
    echo "⏳ Waiting for Qdrant to be ready..."
    for i in {1..30}; do
        if curl -s http://localhost:6333/health >/dev/null 2>&1; then
            echo "✅ Qdrant is ready"
            break
        fi
        sleep 2
        if [ $i -eq 30 ]; then
            echo "❌ Qdrant failed to start"
            exit 1
        fi
    done
fi

# Run document ingestion
echo "📚 Running document ingestion..."
if python ingest.py; then
    echo "✅ Document ingestion completed"
else
    echo "❌ Document ingestion failed"
    exit 1
fi

# Start the FastAPI application
echo "🎯 Starting FastAPI application..."
python main.py