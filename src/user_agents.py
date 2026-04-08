"""
User Agent Module
Provides modern user agents for web requests to avoid bot detection
"""

import random

# Modern user agents for 2026 (Chrome 122, Firefox 124, Edge 122)
MODERN_USER_AGENTS = [
    # Chrome 122 (Latest 2026)
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    # Firefox 124 (Latest 2026)
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:124.0) Gecko/20100101 Firefox/124.0',
    # Edge 122 (Latest 2026)
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0',
    # Chrome 122 macOS
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    # Firefox 124 macOS
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:124.0) Gecko/20100101 Firefox/124.0',
    # Chrome 122 Linux
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
]

# Default user agent (uses first Chrome user agent)
DEFAULT_USER_AGENT = MODERN_USER_AGENTS[0]


def get_random_user_agent():
    """
    Get a random modern user agent from the pool.
    
    Returns:
        str: A random user agent string
    """
    return random.choice(MODERN_USER_AGENTS)


def get_user_agent_with_headers():
    """
    Get a random user agent along with realistic browser headers.
    
    Returns:
        dict: Headers dictionary with User-Agent and other browser headers
    """
    return {
        'User-Agent': get_random_user_agent(),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate, br',
        'DNT': '1',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-User': '?1',
        'Cache-Control': 'max-age=0'
    }
