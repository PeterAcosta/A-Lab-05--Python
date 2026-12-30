"""Check the shared limit on public and admin sign-in forms."""

from secrets import token_urlsafe
from time import time
from unittest.mock import patch

from django.contrib.auth import SESSION_KEY, get_user_model
from django.core.cache import cache
from django.test import Client, TestCase, override_settings
from django.urls import reverse


@override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])
class LoginLimitTests(TestCase):
    """Use separate clients to exercise limits across sessions and forms."""

    @classmethod
    def setUpTestData(cls):
        cls.login = reverse('accounts:login')
        cls.admin_login = reverse('admin:login')
        cls.credentials = {'username': 'operator', 'password': token_urlsafe(24)}
        cls.admin = get_user_model().objects.create_superuser(**cls.credentials)
        cls.invalid = {**cls.credentials, 'password': token_urlsafe(24)}

    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)

    def test_lock_is_shared_across_clients_and_login_forms(self):
        for url in (self.login, self.admin_login):
            with self.subTest(url=url):
                cache.clear()
                with self.assertLogs('apps.accounts', 'WARNING') as logs:
                    for _ in range(4):
                        failed = self.client.post(self.login, self.invalid)
                        self.assertNotContains(failed, 'Too many failed attempts')
                    fifth = self.client.post(self.admin_login, self.invalid)
                    self.assertContains(fifth, 'Too many failed attempts')
                    other_client = Client(REMOTE_ADDR='192.0.2.1')
                    blocked = other_client.post(url, self.credentials)
                    self.assertContains(blocked, 'Too many failed attempts')
                    self.assertNotIn(SESSION_KEY, other_client.session)
                self.assertNotIn(self.invalid['password'], str(logs.output))
                self.assertNotIn(self.credentials['password'], str(logs.output))
                self.assertNotIn(self.credentials['username'], str(logs.output))
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)

    def test_fifth_failure_starts_a_full_cooldown_that_cannot_be_extended(self):
        start = time()
        with self.assertLogs('apps.accounts', 'WARNING'):
            for _ in range(4):
                self.client.post(self.login, self.invalid)
            with patch('time.time', return_value=start + 60):
                self.client.post(self.login, self.invalid)
            with patch('time.time', return_value=start + 959):
                self.assertContains(self.client.post(self.login, self.credentials), 'Too many failed attempts')
        with patch('time.time', return_value=start + 961):
            self.assertEqual(self.client.post(self.admin_login, self.credentials).status_code, 302)
            self.assertIn(SESSION_KEY, self.client.session)

    def test_success_clears_failures_and_other_accounts_are_independent(self):
        second = {'username': 'visitor', 'password': token_urlsafe(24)}
        get_user_model().objects.create_user(**second)
        with self.assertLogs('apps.accounts', 'WARNING'):
            for _ in range(4):
                self.client.post(self.admin_login, self.invalid)
            self.assertEqual(Client().post(self.login, self.credentials).status_code, 302)
            self.assertNotContains(self.client.post(self.login, self.invalid), 'Too many failed attempts')
            for _ in range(4):
                self.client.post(self.login, self.invalid)
        self.assertEqual(self.client.post(self.login, second).status_code, 302)

    def test_unknown_names_get_the_same_limit_and_incomplete_forms_do_not_count(self):
        data = {'username': 'missing', 'password': token_urlsafe(24)}
        for _ in range(5):
            self.client.post(self.login, {'username': 'missing'})
        with self.assertLogs('apps.accounts', 'WARNING'):
            for _ in range(4):
                self.assertNotContains(self.client.post(self.login, data), 'Too many failed attempts')
            self.assertContains(self.client.post(self.login, data), 'Too many failed attempts')
