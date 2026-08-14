"""Test using google-genai SDK directly with explicit httpx timeout."""
import time
import os
from dotenv import load_dotenv
load_dotenv()

# Test 1: Raw google-genai SDK call
print("Test 1: Direct google-genai SDK call...")
start = time.time()
try:
    from google import genai
    client = genai.Client(
        api_key=os.getenv("GOOGLE_API_KEY"),
        http_options={"timeout": 30_000}  # 30s in ms
    )
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Say hello in one word."
    )
    print(f"  Result: {response.text}")
    print(f"  Time: {time.time() - start:.1f}s")
except Exception as e:
    print(f"  ERROR after {time.time() - start:.1f}s: {type(e).__name__}: {e}")

# Test 2: Try with a different model as comparison
print("\nTest 2: Trying gemini-2.0-flash...")
start = time.time()
try:
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents="Say hello in one word."
    )
    print(f"  Result: {response.text}")
    print(f"  Time: {time.time() - start:.1f}s")
except Exception as e:
    print(f"  ERROR after {time.time() - start:.1f}s: {type(e).__name__}: {e}")

# Test 3: Simple HTTP connectivity test
print("\nTest 3: Raw HTTPS connectivity to generativelanguage.googleapis.com...")
start = time.time()
try:
    import httpx
    with httpx.Client(timeout=15) as c:
        r = c.get("https://generativelanguage.googleapis.com/")
        print(f"  Status: {r.status_code}, Time: {time.time() - start:.1f}s")
except Exception as e:
    print(f"  ERROR after {time.time() - start:.1f}s: {type(e).__name__}: {e}")
