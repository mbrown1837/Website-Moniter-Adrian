#!/usr/bin/env python3
"""
Test script to verify URL normalization logic
Tests that duplicate URLs are properly normalized to the same value
"""

from urllib.parse import urlparse, urlunparse

def normalize_url_greenflare(url: str) -> str:
    """Greenflare normalization logic"""
    url = url.strip()
    try:
        parsed = urlparse(url)
        
        # Normalize scheme and domain to lowercase
        scheme = parsed.scheme.lower() if parsed.scheme else 'http'
        netloc = parsed.netloc.lower()
        
        # Normalize path - lowercase for consistency
        path = parsed.path.lower() if parsed.path else '/'
        if len(path) > 1 and path.endswith('/'):
            path = path.rstrip('/')
        if not path:
            path = '/'
        
        # Clean up query parameters - remove empty ones
        query = parsed.query
        if query:
            query = query.strip('=&')
            if not query:
                query = ''
        
        # Remove fragment/anchor
        normalized_parsed = (scheme, netloc, path, parsed.params, query, '')
        return urlunparse(normalized_parsed)
    except Exception as e:
        print(f"Error: {e}")
        return url

def normalize_url_crawler(url: str) -> str:
    """Crawler module normalization logic"""
    import re
    try:
        parsed = urlparse(url)
        
        # Skip anchor-only links
        if parsed.fragment and not parsed.path and not parsed.query:
            return None
        
        # Normalize scheme and domain to lowercase
        scheme = parsed.scheme.lower() if parsed.scheme else "http"
        netloc = parsed.netloc.lower()
        
        # Normalize path - lowercase for consistency
        path = (parsed.path or "/").lower()
        path = re.sub(r"/+$", "", path)  # Remove trailing slashes
        if not path:
            path = "/"
        
        # Clean up query parameters
        query = parsed.query
        if query:
            query = query.strip('=&')
            if not query:
                query = ''
        
        # Remove fragment
        normalized_url = urlunparse((scheme, netloc, path, "", query, ""))
        return normalized_url
    except Exception as e:
        print(f"Error: {e}")
        return url

# Test cases
test_cases = [
    # Root URL variations
    ("https://example.com", "https://example.com/"),
    ("https://example.com/", "https://example.com"),
    ("http://example.com", "http://example.com/"),
    
    # With trailing slash
    ("https://example.com/page", "https://example.com/page/"),
    ("https://example.com/page/", "https://example.com/page"),
    
    # With empty query params
    ("https://example.com/page", "https://example.com/page?="),
    ("https://example.com/page", "https://example.com/page?&"),
    ("https://example.com/page?=", "https://example.com/page?&"),
    
    # With anchors
    ("https://example.com/page", "https://example.com/page#section"),
    ("https://example.com/page#top", "https://example.com/page#bottom"),
    
    # Case sensitivity
    ("https://Example.com/Page", "https://example.com/page"),
    ("https://EXAMPLE.COM/PAGE", "https://example.com/page"),
    
    # Multiple trailing slashes
    ("https://example.com/page", "https://example.com/page//"),
    ("https://example.com/page", "https://example.com/page///"),
]

print("=" * 80)
print("URL NORMALIZATION TEST")
print("=" * 80)

print("\n1. Testing Greenflare Normalization:")
print("-" * 80)
for url1, url2 in test_cases:
    norm1 = normalize_url_greenflare(url1)
    norm2 = normalize_url_greenflare(url2)
    match = "✅ SAME" if norm1 == norm2 else "❌ DIFFERENT"
    print(f"{match}")
    print(f"  URL1: {url1}")
    print(f"  URL2: {url2}")
    print(f"  Normalized1: {norm1}")
    print(f"  Normalized2: {norm2}")
    print()

print("\n2. Testing Crawler Module Normalization:")
print("-" * 80)
for url1, url2 in test_cases:
    norm1 = normalize_url_crawler(url1)
    norm2 = normalize_url_crawler(url2)
    match = "✅ SAME" if norm1 == norm2 else "❌ DIFFERENT"
    print(f"{match}")
    print(f"  URL1: {url1}")
    print(f"  URL2: {url2}")
    print(f"  Normalized1: {norm1}")
    print(f"  Normalized2: {norm2}")
    print()

print("\n3. Consistency Check (Both modules should produce same result):")
print("-" * 80)
all_urls = set()
for url1, url2 in test_cases:
    all_urls.add(url1)
    all_urls.add(url2)

inconsistent = []
for url in sorted(all_urls):
    norm_gf = normalize_url_greenflare(url)
    norm_cm = normalize_url_crawler(url)
    if norm_gf != norm_cm:
        inconsistent.append((url, norm_gf, norm_cm))

if inconsistent:
    print("❌ INCONSISTENCIES FOUND:")
    for url, norm_gf, norm_cm in inconsistent:
        print(f"  URL: {url}")
        print(f"    Greenflare: {norm_gf}")
        print(f"    Crawler:    {norm_cm}")
        print()
else:
    print("✅ Both modules produce consistent results!")

print("=" * 80)
