#!/usr/bin/env python3
"""
Scrape API documentation pages and add to index
Usage: python scrape_api_docs.py <url> [output_file]
"""

import requests
import sys
from bs4 import BeautifulSoup
from pathlib import Path


def scrape_webpage(url: str) -> str:
    """Scrape content from a webpage"""
    try:
        print(f"🌐 Scraping {url}...")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Get text
        text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return text
    except Exception as e:
        print(f"❌ Error scraping {url}: {e}")
        return ""


def save_to_file(content: str, filename: str):
    """Save scraped content to file"""
    try:
        output_path = Path(filename)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ Saved to {filename}")
        return True
    except Exception as e:
        print(f"❌ Error saving file: {e}")
        return False


def main():
    print("=" * 60)
    print("API Documentation Scraper")
    print("=" * 60)
    print()
    
    if len(sys.argv) < 2:
        print("Usage: python scrape_api_docs.py <url> [output_file]")
        print("Example: python scrape_api_docs.py https://api.example.com/docs api_docs.txt")
        sys.exit(1)
    
    url = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "scraped_docs.txt"
    
    # Scrape content
    content = scrape_webpage(url)
    
    if content:
        print(f"\n📝 Scraped {len(content)} characters")
        
        # Save to file
        if save_to_file(content, output_file):
            print(f"\n🎉 Documentation scraped successfully!")
            print(f"💡 Now copy {output_file} to /index volume and run:")
            print(f"   python update_index.py")
        else:
            sys.exit(1)
    else:
        print("\n❌ Failed to scrape documentation!")
        sys.exit(1)


if __name__ == "__main__":
    main()
