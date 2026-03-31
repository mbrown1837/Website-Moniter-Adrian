import unittest
from unittest.mock import patch, MagicMock
import os

from src import alerter


class TestAlerterEmail(unittest.TestCase):
    @patch('src.alerter.smtplib.SMTP')
    @patch('src.alerter.smtplib.SMTP_SSL')
    def test_send_email_alert_success(self, mock_ssl, mock_smtp):
        mock_smtp_inst = MagicMock()
        mock_ssl_inst = MagicMock()
        mock_smtp.return_value = mock_smtp_inst
        mock_ssl.return_value = mock_ssl_inst

        env = {
            'SMTP_SERVER': 'smtp.example.com',
            'SMTP_PORT': '587',
            'SMTP_USERNAME': 'user',
            'SMTP_PASSWORD': 'pass',
            'NOTIFICATION_EMAIL_FROM': 'noreply@example.com',
        }
        with patch.dict(os.environ, env, clear=False):
            ok = alerter.send_email_alert(
                subject='Test',
                body_html='<p>Hello</p>',
                body_text='Hello',
                recipient_emails=['to@example.com']
            )
        self.assertTrue(ok)
        self.assertTrue(mock_smtp_inst.send_message.called or mock_ssl_inst.send_message.called)

    def test_send_email_alert_missing_config(self):
        with patch.dict(os.environ, {}, clear=True):
            ok = alerter.send_email_alert(
                subject='Test',
                body_html='<p>Hello</p>',
                body_text='Hello',
                recipient_emails=['to@example.com']
            )
        self.assertFalse(ok)

    @patch('src.alerter.smtplib.SMTP')
    @patch('src.alerter.smtplib.SMTP_SSL')
    def test_send_ssl_alert(self, mock_ssl, mock_smtp):
        mock_smtp.return_value = MagicMock()
        mock_ssl.return_value = MagicMock()

        env = {
            'SMTP_SERVER': 'smtp.example.com',
            'SMTP_PORT': '587',
            'SMTP_USERNAME': 'user',
            'SMTP_PASSWORD': 'pass',
            'NOTIFICATION_EMAIL_FROM': 'noreply@example.com',
        }
        with patch.dict(os.environ, env, clear=False):
            website = {"name": "Site A", "url": "https://a", "notification_emails": ["to@example.com"]}
            ssl_ok = alerter.send_ssl_alert(website, {"ssl_ok": True})
            self.assertTrue(ssl_ok)


if __name__ == '__main__':
    unittest.main()

