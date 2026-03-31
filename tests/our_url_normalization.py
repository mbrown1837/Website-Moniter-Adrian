import unittest
from src.app import normalize_url_input

class TestUrlNormalization(unittest.TestCase):
    def test_bare_domain(self):
        self.assertEqual(normalize_url_input('example.com'), 'https://example.com')

    def test_with_http(self):
        self.assertEqual(normalize_url_input('http://example.com'), 'https://example.com')

    def test_with_https(self):
        self.assertEqual(normalize_url_input('https://example.com'), 'https://example.com')

    def test_www_and_slash(self):
        self.assertEqual(normalize_url_input('https://www.Example.com/'), 'https://www.Example.com')

    def test_subdomain(self):
        self.assertEqual(normalize_url_input('blog.example.com'), 'https://blog.example.com')

    def test_with_port(self):
        self.assertEqual(normalize_url_input('https://example.com:443/'), 'https://example.com:443')

    def test_empty(self):
        self.assertEqual(normalize_url_input(''), '')

if __name__ == '__main__':
    unittest.main()