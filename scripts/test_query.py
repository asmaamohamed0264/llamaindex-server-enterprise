#!/usr/bin/env python3
"""
Test script for querying the LlamaIndex server
Usage: python test_query.py "Your question here"
"""

import requests
import sys
import json
from typing import Optional

# Configuration
SERVER_URL = "http://localhost:8000"


def test_query(question: str, top_k: int = 5) -> Optional[dict]:
    """Send a query to the LlamaIndex server"""
    try:
        response = requests.post(
            f"{SERVER_URL}/query",
            json={"query": question, "top_k": top_k},
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Error querying server: {e}")
        return None


def check_health() -> bool:
    """Check if server is healthy"""
    try:
        response = requests.get(f"{SERVER_URL}/health", timeout=5)
        response.raise_for_status()
        data = response.json()
        print(f"✅ Server status: {data['status']}")
        print(f"📊 Index loaded: {data['index_loaded']}")
        return data['index_loaded']
    except requests.exceptions.RequestException as e:
        print(f"❌ Server not reachable: {e}")
        return False


def main():
    print("=" * 60)
    print("LlamaIndex Server - Query Test")
    print("=" * 60)
    print()
    
    # Check health
    print("🔍 Checking server health...")
    if not check_health():
        print("\n⚠️  Server is not ready. Make sure:")
        print("   1. The server is running (docker-compose up)")
        print("   2. The index has been built (POST /reindex)")
        sys.exit(1)
    
    print()
    
    # Get query from command line or prompt
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
    else:
        question = input("❓ Enter your question: ")
    
    if not question.strip():
        print("❌ No question provided!")
        sys.exit(1)
    
    print(f"\n🚀 Querying: '{question}'")
    print("-" * 60)
    
    # Send query
    result = test_query(question)
    
    if result:
        print(f"\n✅ Answer:")
        print(f"{result['answer']}\n")
        
        if result.get('sources'):
            print(f"📚 Sources:")
            for i, source in enumerate(result['sources'], 1):
                print(f"   {i}. {source}")
        
        print(f"\n📊 Metadata:")
        print(json.dumps(result.get('metadata', {}), indent=2))
    else:
        print("\n❌ Query failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
