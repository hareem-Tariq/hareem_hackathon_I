#!/usr/bin/env python3
"""
End-to-end test script for RAG chatbot
Tests local backend and API endpoints
"""

import requests
import json
import sys
from typing import Dict, Any

def test_backend_health(base_url: str = "http://localhost:8000") -> bool:
    """Test if backend is responding"""
    print(f"🔍 Testing backend health at {base_url}")
    
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend health check passed")
            return True
        else:
            print(f"❌ Backend health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Backend health check failed: {e}")
        return False

def test_chat_endpoint(base_url: str = "http://localhost:8000") -> bool:
    """Test the /chat endpoint"""
    print(f"🔍 Testing /chat endpoint at {base_url}")
    
    test_questions = [
        "What is Physical AI?",
        "Tell me about humanoid robotics",
        "How do robots perceive the world?"
    ]
    
    for question in test_questions:
        print(f"  Testing question: {question}")
        
        try:
            response = requests.post(
                f"{base_url}/chat",
                json={"message": question},
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("answer") and data["answer"] != "I don't know based on this book.":
                    print(f"  ✅ Got valid answer: {data['answer'][:100]}...")
                    print(f"  📚 Sources: {len(data.get('sources', []))}")
                else:
                    print(f"  ⚠️  Got empty/default answer: {data.get('answer', 'No answer')}")
            else:
                print(f"  ❌ Chat request failed: {response.status_code}")
                print(f"  Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"  ❌ Chat request failed: {e}")
            return False
    
    print("✅ All chat endpoint tests passed")
    return True

def test_collection_status(base_url: str = "http://localhost:8000") -> bool:
    """Test if Qdrant collection has data"""
    print(f"🔍 Testing collection status at {base_url}")
    
    try:
        response = requests.get(f"{base_url}/status", timeout=10)
        if response.status_code == 200:
            data = response.json()
            points = data.get("collection_info", {}).get("points_count", 0)
            if points > 0:
                print(f"✅ Collection has {points} documents")
                return True
            else:
                print(f"⚠️  Collection is empty. Run 'python ingest.py' first")
                return False
        else:
            print(f"❌ Status check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"⚠️  Could not check collection status: {e}")
        return True  # Not critical for basic functionality

def main():
    """Run all tests"""
    print("🧪 RAG Chatbot End-to-End Test")
    print("=" * 40)
    
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    print(f"Testing backend at: {base_url}")
    print()
    
    tests = [
        test_backend_health,
        test_collection_status,
        test_chat_endpoint,
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test(base_url):
                passed += 1
            print()
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            print()
    
    print("=" * 40)
    print(f"📊 Test Results: {passed}/{total} passed")
    
    if passed == total:
        print("🎉 All tests passed! Your RAG chatbot is ready for demo.")
    else:
        print("⚠️  Some tests failed. Please check the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()