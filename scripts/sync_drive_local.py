#!/usr/bin/env python3
"""
Sync Google Drive files to local /index directory
Usage: python sync_drive_local.py
"""

import requests
import sys

SERVER_URL = "http://localhost:8000"


def sync_drive_files():
    """Download Drive files list and trigger reindex"""
    print("📥 Fetching Drive files...")
    try:
        response = requests.get(f"{SERVER_URL}/drive-files", timeout=30)
        response.raise_for_status()
        data = response.json()
        
        if data['success']:
            print(f"\n✅ Found {data['count']} files in Drive:")
            for i, file in enumerate(data['files'][:10], 1):
                print(f"   {i}. {file['name']} ({file['mimeType']})")
            
            if data['count'] > 10:
                print(f"   ... and {data['count'] - 10} more")
            
            # Trigger reindex to download and process
            print("\n🔄 Triggering reindex to process files...")
            reindex_response = requests.post(f"{SERVER_URL}/reindex", timeout=300)
            reindex_response.raise_for_status()
            reindex_data = reindex_response.json()
            
            print(f"\n✅ Sync completed!")
            print(f"   Documents indexed: {reindex_data['documents_indexed']}")
            return True
        else:
            print("❌ Failed to fetch Drive files")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Error: {e}")
        return False


def main():
    print("=" * 60)
    print("LlamaIndex Server - Sync Google Drive")
    print("=" * 60)
    print()
    
    if sync_drive_files():
        print("\n🎉 Drive sync successful!")
    else:
        print("\n❌ Drive sync failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
