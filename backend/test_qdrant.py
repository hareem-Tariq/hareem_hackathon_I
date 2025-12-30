"""Test Qdrant connection and vector store"""
import os
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
from qdrant_client import QdrantClient

# Load environment variables
load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION_NAME", "book")

print(f"Testing Qdrant connection...")
print(f"URL: {QDRANT_URL}")
print(f"Collection: {COLLECTION_NAME}")
print("-" * 50)

try:
    # Connect to Qdrant
    client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
    print("✓ Connected to Qdrant successfully")
    
    # Get collections
    collections = client.get_collections()
    collection_names = [col.name for col in collections.collections]
    print(f"✓ Available collections: {collection_names}")
    
    # Check if 'book' collection exists
    if COLLECTION_NAME in collection_names:
        print(f"✓ Collection '{COLLECTION_NAME}' exists")
        
        # Get collection info
        collection = client.get_collection(collection_name=COLLECTION_NAME)
        print(f"✓ Points count: {collection.points_count}")
        print(f"✓ Vector size: {collection.config.params.vectors.size}")
        print(f"✓ Distance metric: {collection.config.params.vectors.distance}")
        
        if collection.points_count > 0:
            print(f"\n✓✓✓ SUCCESS: Collection has {collection.points_count} vectors indexed!")
        else:
            print(f"\n⚠ WARNING: Collection exists but has 0 points. Run ingest.py to index data.")
    else:
        print(f"✗ Collection '{COLLECTION_NAME}' NOT found")
        print(f"Available collections: {collection_names}")
        
except Exception as e:
    print(f"✗ ERROR: {e}")
    import traceback
    traceback.print_exc()
