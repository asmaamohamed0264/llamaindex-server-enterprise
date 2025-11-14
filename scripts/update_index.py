#!/usr/bin/env python3
"""
Trigger reindexing of all documents
Usage: python update_index.py
"""

import requests
import sys
import time

SERVER_URL = "http://localhost:8000"


def trigger_reindex():
    """Trigger server reindexing"""
    print("🔄 Triggering reindex...")
    try:
        response = requests.post(f"{SERVER_URL}/reindex", timeout=300)
        response.raise_for_status()
        data = response.json()
        
        print("\n✅ Reindex completed!")
        print(f"   Success: {data['success']}")
        print(f"   Message: {data['message']}")
        print(f"   Documents indexed: {data['documents_indexed']}")
        
        if 'sources' in data:
            print(f"\n📊 Sources breakdown:")
            for source, count in data['sources'].items():
                print(f"   - {source}: {count} documents")
        
        return True
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Reindex failed: {e}")
        return False


def main():
    print("=" * 60)
    print("LlamaIndex Server - Trigger Reindex")
    print("=" * 60)
    print()
    
    # Check if server is up
    try:
        response = requests.get(f"{SERVER_URL}/health", timeout=5)
        response.raise_for_status()
        print("✅ Server is running\n")
    except:
        print("❌ Server not reachable! Make sure docker-compose is up.")
        sys.exit(1)
    
    # Trigger reindex
    if trigger_reindex():
        print("\n🎉 Index updated successfully!")
    else:
        print("\n❌ Failed to update index.")
        sys.exit(1)


if __name__ == "__main__":
    main()
