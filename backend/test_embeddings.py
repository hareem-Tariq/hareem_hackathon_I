#!/usr/bin/env python3
"""
Test script to verify local embeddings are working correctly
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from sentence_transformers import SentenceTransformer

def test_embeddings():
    """Test local embeddings functionality"""
    print("Testing sentence-transformers local embeddings...")
    
    try:
        # Load model
        print("Loading model: sentence-transformers/all-MiniLM-L6-v2")
        model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
        
        # Test embedding
        test_text = "This is a test document about robotics and AI."
        print(f"Test text: {test_text}")
        
        embedding = model.encode(test_text, normalize_embeddings=True)
        print(f"Embedding dimension: {len(embedding)}")
        print(f"Embedding sample: {embedding[:5].tolist()}")
        
        # Test multiple texts
        texts = [
            "Robotics fundamentals and kinematics",
            "Artificial intelligence in physical world",
            "Computer vision for robots"
        ]
        
        embeddings = model.encode(texts, normalize_embeddings=True)
        print(f"Batch embeddings shape: {embeddings.shape}")
        
        print("✅ Local embeddings working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ Error testing embeddings: {e}")
        return False

if __name__ == "__main__":
    test_embeddings()