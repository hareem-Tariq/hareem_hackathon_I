# RAG Chatbot - Start Server (Windows)

## SUMMARY OF FIXES APPLIED

### ✅ Fixed Issues:
1. **PyTorch DLL Error (WinError 126)** - Reinstalled torch 2.0.1+cpu (Windows-compatible)
2. **Qdrant Client Version** - Upgraded from 1.7.3 to 1.16.2
3. **Sentence-Transformers** - Upgraded from 2.2.2 to 5.2.0
4. **Groq Client** - Upgraded from 0.4.1 to 1.0.0
5. **Scipy Import Error** - Reinstalled scipy 1.16.3

### ✅ Verified Working:
- ✓ Python 3.11.9 in .venv
- ✓ Qdrant connection (113 vectors indexed in 'book' collection)
- ✓ Vector search returns relevant chunks
- ✓ Groq LLM API (llama-3.1-8b-instant)
- ✓ Complete RAG pipeline (search → context → LLM → answer)

---

## HOW TO START THE SERVER

### Option 1: Using the Custom Script (Recommended)
```powershell
# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Navigate to backend
cd backend

# Start the server
python run_server.py
```

### Option 2: Using Uvicorn Directly
```powershell
# Activate virtual environment  
.\.venv\Scripts\Activate.ps1

# Start server (from project root)
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

### Option 3: Batch File (Easy)
Create a file `start_server.bat`:
```batch
@echo off
call .venv\Scripts\activate.bat
cd backend
python run_server.py
pause
```

Then double-click to run.

---

## TESTING THE CHATBOT

### Test 1: Health Check
```powershell
python backend\test_api.py
```

### Test 2: Manual Curl Test
```powershell
curl -X POST http://localhost:8000/chat `
  -H "Content-Type: application/json" `
  -d '{"question":"What is Physical AI?"}'
```

### Test 3: Browser Test
Open your browser to:
- Health: http://localhost:8000/health
- API Docs: http://localhost:8000/docs

---

## EXPECTED STARTUP SEQUENCE

You should see these messages in order:
1. `INFO: Started server process [PID]`
2. `INFO: Waiting for application startup.`
3. `INFO:main:Starting RAG Chatbot API...`
4. `INFO:app.vector_store:Connecting to Qdrant: https://...`
5. `INFO:app.vector_store:Loading embedding model: sentence-transformers/all-MiniLM-L6-v2`
6. `INFO:app.vector_store:Embedding dimension: 384`
7. `INFO:app.vector_store:Collection already exists: book`
8. `INFO:main:RAG Chatbot API started successfully`
9. `INFO: Application startup complete.`
10. `INFO: Uvicorn running on http://0.0.0.0:8000`

⚠️ **Note**: Steps 5-6 take 20-30 seconds (model loading is slow on first run)

---

## TROUBLESHOOTING

### If server crashes with "CancelledError":
This is a known Windows asyncio issue. The server actually starts successfully before the error.  
**Solution**: Use `run_server.py` which includes Windows event loop fixes.

### If port 8000 is already in use:
```powershell
# Find the process using port 8000
netstat -ano | findstr :8000

# Kill it (replace PID with actual process ID)
taskkill /PID <PID> /F
```

### If imports fail:
```powershell
# Reinstall all dependencies
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
```

---

## FRONTEND CONNECTION

Once the backend is running on `http://localhost:8000`, your frontend should automatically connect.

The chatbot is configured to:
- Accept questions in natural language
- Search Qdrant for relevant context (top 5 chunks)
- Generate answers using Groq's llama-3.1-8b-instant
- Return answers with source attribution

---

## PRODUCTION DEPLOYMENT

For production on Windows Server:
```powershell
# Install waitress (production WSGI server)
pip install waitress

# Run with waitress
waitress-serve --host=0.0.0.0 --port=8000 backend.main:app
```

For Linux/cloud deployment, use the existing `deploy.sh` or `Procfile`.

---

## QUICK START (TL;DR)

```powershell
.\.venv\Scripts\Activate.ps1
cd backend
python run_server.py
```

Wait for "RAG Chatbot API started successfully", then test:
```powershell
python test_api.py
```

**Expected result**: Chatbot answers "What is Physical AI?" correctly! 🎉
