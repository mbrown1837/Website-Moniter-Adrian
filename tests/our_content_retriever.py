import unittest
from unittest.mock import patch

from src import content_retriever


class DummyResponse:
    def __init__(self, status_code=200, text='', headers=None, reason='OK'):
        self.status_code = status_code
        self.text = text
        self.headers = headers or {'Content-Type': 'text/html'}
        self.reason = reason
    def raise_for_status(self):
        if self.status_code >= 400:
            from requests import HTTPError
            e = HTTPError(f"{self.status_code} {self.reason}")
            e.response = self
            raise e


class TestContentRetriever(unittest.TestCase):
    @patch('src.content_retriever._get_retry_session')
    def test_fetch_success(self, mock_get_session):
        class Session:
            def get(self, url, headers=None, timeout=10, allow_redirects=True):
                return DummyResponse(200, '<html>ok</html>')
        mock_get_session.return_value = Session()
        status, ctype, content, err = content_retriever.fetch_website_content('https://example.com')
        self.assertEqual(status, 200)
        self.assertIn('text/html', ctype)
        self.assertIn('ok', content)
        self.assertIsNone(err)

    @patch('src.content_retriever._get_retry_session')
    def test_fetch_http_error(self, mock_get_session):
        class Session:
            def get(self, url, headers=None, timeout=10, allow_redirects=True):
                return DummyResponse(500, 'error', reason='Internal Server Error')
        mock_get_session.return_value = Session()
        status, ctype, content, err = content_retriever.fetch_website_content('https://example.com')
        self.assertEqual(status, 500)
        self.assertIn('error', content)
        self.assertIsNotNone(err)


if __name__ == '__main__':
    unittest.main()

