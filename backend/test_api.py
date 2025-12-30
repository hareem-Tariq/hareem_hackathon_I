"""Test the chatbot API endpoint"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

print("=" * 70)
print("TESTING RAG CHATBOT API")
print("=" * 70)

# Test 1: Health check
print("\n[1/3] Testing health endpoint...")
try:
    response = requests.get(f"{BASE_URL}/health", timeout=5)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print("✓ Health check passed!")
except Exception as e:
    print(f"✗ Health check failed: {e}")
    print("NOTE: Server may not be running yet. Start it with: python run_server.py")
    exit(1)

# Test 2: Root endpoint
print("\n[2/3] Testing root endpoint...")
try:
    response = requests.get(BASE_URL, timeout=5)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print("✓ Root endpoint working!")
except Exception as e:
    print(f"✗ Failed: {e}")

# Test 3: Chat endpoint
print("\n[3/3] Testing chat endpoint...")
print("Question: 'What is Physical AI?'")
try:
    response = requests.post(
        f"{BASE_URL}/chat",
        json={"question": "What is Physical AI?"},
        timeout=30
    )
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("\n" + "=" * 70)
        print("ANSWER:")
        print("=" * 70)
        print(data["answer"])
        print("=" * 70)
        print(f"\nContext chunks used: {data['context_count']}")
        print("\n✓✓✓ SUCCESS: Chatbot is working perfectly!")
    else:
        print(f"✗ Error: {response.text}")
except Exception as e:
    print(f"✗ Failed: {e}")

print("\n" + "=" * 70)
