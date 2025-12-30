"""Test Groq LLM API"""
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

print("Testing Groq API...")
print("-" * 50)

try:
    client = Groq(api_key=GROQ_API_KEY)
    print("✓ Groq client initialized")
    
    # Test with llama-3.1-8b-instant
    model = "llama-3.1-8b-instant"
    print(f"Testing model: {model}")
    
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "What is 2+2? Answer in one word."}
        ],
        temperature=0.2,
        max_tokens=50
    )
    
    answer = response.choices[0].message.content.strip()
    print(f"✓ Response received: {answer}")
    print(f"\n✓✓✓ SUCCESS: Groq API is working with {model}!")
    
except Exception as e:
    print(f"✗ ERROR: {e}")
    import traceback
    traceback.print_exc()
