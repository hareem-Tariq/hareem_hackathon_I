# 🚀 Demo Setup Guide

## Prerequisites
- Python 3.11+
- Node.js 16+
- Heroku CLI (for deployment)

## 1. Backend Local Setup
```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export GOOGLE_API_KEY="your-gemini-api-key-here"
export QDRANT_URL="https://your-cluster-url.aws.cloud.qdrant.io:6333"
export QDRANT_API_KEY="your-qdrant-api-key-here"

# Run document ingestion (one-time)
python ingest.py

# Start backend server
python main.py
```

## 2. Frontend Local Setup
```bash
cd docs-site

# Install dependencies
npm install

# Start development server
npm start
```

## 3. Test Everything
```bash
cd backend

# Run end-to-end tests
python test_e2e.py

# Test specific endpoint
python test_e2e.py http://localhost:8000
```

## 4. Heroku Deployment

### Option A: PowerShell Script (Windows)
```powershell
cd backend
.\deploy.ps1
```

### Option B: Manual Steps
```bash
cd backend

# Create app
heroku create your-app-name

# Set config vars
heroku config:set GOOGLE_API_KEY="your-key"
heroku config:set QDRANT_URL="your-url"
heroku config:set QDRANT_API_KEY="your-key"

# Deploy
git add . && git commit -m "Deploy"
git push heroku main

# Run ingestion
heroku run python ingest.py
```

## 5. Update Frontend for Production
In `docs-site/src/components/RAGChatbot/index.tsx`, update:
```typescript
const API_BASE_URL = "https://your-app.herokuapp.com";
```

## 6. Demo Commands

### Start Local Demo
```bash
# Terminal 1 - Backend
cd backend && python main.py

# Terminal 2 - Frontend
cd docs-site && npm start
```

### Test Production
```bash
cd backend
python test_e2e.py https://your-app.herokuapp.com
```

## ✅ Demo Checklist
- [ ] Backend responds at localhost:8000
- [ ] Frontend loads at localhost:3000
- [ ] Chatbot widget appears on docs pages
- [ ] Chatbot responds to questions
- [ ] Production backend deployed to Heroku
- [ ] End-to-end tests pass

## 🎯 Judge Demo Script
1. "This is a RAG chatbot that answers questions about Physical AI using the textbook content"
2. Show floating chatbot widget
3. Ask: "What is Physical AI?" 
4. Show retrieved sources and generated answer
5. Explain: "Local embeddings + Qdrant vector DB + Gemini Pro for answers"