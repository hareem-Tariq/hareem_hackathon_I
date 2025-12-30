"""Test vector search in Qdrant"""
import os
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

# Load environment variables
load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION_NAME", "book")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

print("Testing vector search...")
print(f"Question: 'What is Physical AI?'")
print("-" * 50)

try:
    # Initialize embedding model
    print("Loading embedding model...")
    model = SentenceTransformer(EMBEDDING_MODEL)
    print(f"✓ Model loaded. Dimension: {model.get_sentence_embedding_dimension()}")
    
    # Connect to Qdrant
    client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
    print("✓ Connected to Qdrant")
    
    # Create query embedding
    query = "What is Physical AI?"
    query_embedding = model.encode(query, normalize_embeddings=True).tolist()
    print(f"✓ Query embedding created (dimension: {len(query_embedding)})")
    
    # Search
    search_result = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding,
        limit=3,
        with_payload=True
    )
    
    points = search_result.points if hasattr(search_result, 'points') else []
    print(f"\n✓ Retrieved {len(points)} chunks")
    
    for i, hit in enumerate(points, 1):
        payload = hit.payload if hasattr(hit, 'payload') else {}
        text = payload.get("text", "")
        score = hit.score if hasattr(hit, 'score') else 0
        
        print(f"\n--- Chunk {i} (Score: {score:.4f}) ---")
        print(text[:300] + "..." if len(text) > 300 else text)
        
    if len(points) > 0:
        print("\n✓✓✓ SUCCESS: Search is working!")
    else:
        print("\n⚠ WARNING: No results found")
        
except Exception as e:
    print(f"✗ ERROR: {e}")
    import traceback
    traceback.print_exc()
