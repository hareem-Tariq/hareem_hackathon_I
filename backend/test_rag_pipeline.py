"""End-to-end RAG test"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from groq import Groq

load_dotenv()

print("=" * 60)
print("COMPLETE RAG PIPELINE TEST")
print("=" * 60)

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION_NAME", "book")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

query = "What is Physical AI?"
print(f"\nQuery: '{query}'")
print("-" * 60)

try:
    # Step 1: Load embedding model
    print("\n[1/4] Loading embedding model...")
    model = SentenceTransformer(EMBEDDING_MODEL)
    print(f"✓ Model loaded (dimension: {model.get_sentence_embedding_dimension()})")
    
    # Step 2: Search Qdrant
    print("\n[2/4] Searching Qdrant...")
    client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
    query_embedding = model.encode(query, normalize_embeddings=True).tolist()
    
    search_result = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding,
        limit=3,
        with_payload=True
    )
    
    chunks = []
    points = search_result.points if hasattr(search_result, 'points') else []
    
    for hit in points:
        payload = hit.payload if hasattr(hit, 'payload') else {}
        text = payload.get("text", "")
        if text:
            chunks.append(text.strip())
    
    print(f"✓ Retrieved {len(chunks)} chunks")
    
    # Step 3: Build context
    print("\n[3/4] Building context...")
    max_context_chars = 2000
    context_parts = []
    current_length = 0
    separator = "\n\n---\n\n"
    
    for chunk in chunks:
        normalized = " ".join(chunk.split())
        if not normalized:
            continue
            
        separator_length = len(separator) if context_parts else 0
        remaining = max_context_chars - (current_length + separator_length)
        
        if remaining <= 0:
            break
            
        segment = normalized[:remaining]
        context_parts.append(segment)
        current_length += separator_length + len(segment)
    
    context = separator.join(context_parts)
    print(f"✓ Context: {len(context)} chars, {len(context_parts)} chunks")
    
    # Step 4: Query Groq
    print("\n[4/4] Querying Groq LLM...")
    groq_client = Groq(api_key=GROQ_API_KEY)
    
    system_prompt = "Answer ONLY using the provided context. If the answer is not present, say you don't know."
    user_prompt = f"Context:\n{context}\n\nQuestion: {query}"
    
    response = groq_client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.2,
        max_tokens=300
    )
    
    answer = response.choices[0].message.content.strip()
    print(f"✓ Response received ({len(answer)} chars)")
    
    print("\n" + "=" * 60)
    print("FINAL ANSWER:")
    print("=" * 60)
    print(answer)
    print("=" * 60)
    
    print("\n✓✓✓ SUCCESS: Complete RAG pipeline is working!")
    
except Exception as e:
    print(f"\n✗ ERROR: {e}")
    import traceback
    traceback.print_exc()
