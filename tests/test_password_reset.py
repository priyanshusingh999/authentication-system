import unittest
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from types import SimpleNamespace
from urllib.parse import urlparse
from unittest.mock import patch

from werkzeug.security import check_password_hash

from app import app
from routes import authentication


class FakeResetCollection:
    def __init__(self):
        self.record = None

    def delete_many(self, query):
        self.record = None

    def insert_one(self, record):
        record['_id'] = 'reset-id'
        self.record = record

    def find_one(self, query):
        if (
            not self.record
            or self.record['token_hash'] != query['token_hash']
            or 'used_at' in self.record
            or self.record['expires_at'] <= query['expires_at']['$gt']
        ):
            return None
        return self.record.copy()

    def update_one(self, query, update):
        if (
            not self.record
            or self.record['_id'] != query['_id']
            or 'used_at' in self.record
            or self.record['expires_at'] <= query['expires_at']['$gt']
        ):
            return SimpleNamespace(matched_count=0)

        self.record.update(update['$set'])
        return SimpleNamespace(matched_count=1)

    def delete_one(self, query):
        if self.record and (
            self.record.get('_id') == query.get('_id')
            or self.record.get('token_hash') == query.get('token_hash')
        ):
            self.record = None


class FakeUsersCollection:
    def __init__(self):
        self.password_hash = None

    def update_one(self, query, update):
        self.password_hash = update['$set']['password']
        return SimpleNamespace(matched_count=1)


class PasswordResetTests(unittest.TestCase):
    def setUp(self):
        self.reset_collection = FakeResetCollection()
        self.users_collection = FakeUsersCollection()
        self.sent_emails = []
        self.patchers = [
            patch.object(authentication, 'get_user_by_email', return_value={'email': 'user@example.com'}),
            patch.object(authentication, 'ensure_indexes'),
            patch.object(authentication, 'password_reset_collection', self.reset_collection),
            patch.object(authentication, 'users_collection', self.users_collection),
            patch.object(
                authentication,
                'send_password_reset_email',
                side_effect=lambda email, link: self.sent_emails.append((email, link)),
            ),
        ]
        for patcher in self.patchers:
            patcher.start()
            self.addCleanup(patcher.stop)

        self.old_testing = app.config.get('TESTING')
        self.old_public_base_url = app.config.get('PUBLIC_BASE_URL')
        app.config.update(TESTING=True, PUBLIC_BASE_URL='https://auth.example.com')
        self.addCleanup(self.restore_app_config)
        self.client = app.test_client()

    def restore_app_config(self):
        app.config['TESTING'] = self.old_testing
        app.config['PUBLIC_BASE_URL'] = self.old_public_base_url

    def request_reset_link(self):
        response = self.client.post(
            '/forgot-password',
            data={'email': 'user@example.com'},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(self.sent_emails), 1)
        return self.sent_emails[0][1]

    def test_reset_link_updates_password_and_cannot_be_reused(self):
        reset_url = self.request_reset_link()
        token = urlparse(reset_url).path.rsplit('/', 1)[-1]

        self.assertTrue(reset_url.startswith('https://auth.example.com/reset-password/'))
        self.assertEqual(
            self.reset_collection.record['token_hash'],
            sha256(token.encode('utf-8')).hexdigest(),
        )
        self.assertNotIn('token', self.reset_collection.record)
        self.assertEqual(self.client.get(reset_url).status_code, 200)

        invalid_password = self.client.post(
            reset_url,
            data={'password': 'short', 'confirm_password': 'short'},
        )
        self.assertEqual(invalid_password.status_code, 200)

        response = self.client.post(
            reset_url,
            data={
                'password': 'a-long-new-password',
                'confirm_password': 'a-long-new-password',
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(check_password_hash(self.users_collection.password_hash, 'a-long-new-password'))
        self.assertEqual(self.client.get(reset_url).status_code, 302)

    def test_expired_reset_link_is_rejected(self):
        reset_url = self.request_reset_link()
        self.reset_collection.record['expires_at'] = datetime.now(timezone.utc) - timedelta(seconds=1)

        self.assertEqual(self.client.get(reset_url).status_code, 302)
        self.assertIsNone(self.users_collection.password_hash)


if __name__ == '__main__':
    unittest.main()
