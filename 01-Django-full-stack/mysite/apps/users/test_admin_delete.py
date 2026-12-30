"""Check individual and bulk account deletion in Django admin."""

from django.contrib.admin.helpers import ACTION_CHECKBOX_NAME
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from .models import User


class AdminDeleteTests(TestCase):
    """Apply the directory's account boundaries to the admin site."""

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser(username='admin')
        cls.non_staff_admin = User.objects.create_user(username='non-staff-admin', is_superuser=True)
        cls.staff = User.objects.create_user(username='staff', is_staff=True)
        cls.staff.user_permissions.add(
            Permission.objects.get_by_natural_key('view_user', 'users', 'user'),
            Permission.objects.get_by_natural_key('delete_user', 'users', 'user'),
        )
        cls.member = User.objects.create_user(username='member')
        cls.directory = reverse('admin:users_user_changelist')

    def assert_delete_denied(self, account):
        change = reverse('admin:users_user_change', args=[account.pk])
        delete = reverse('admin:users_user_delete', args=[account.pk])
        self.assertNotContains(self.client.get(change), f'href="{delete}"')
        self.assertEqual(self.client.get(delete).status_code, 403)
        self.assertEqual(self.client.post(delete, {'post': 'yes'}).status_code, 403)
        self.assertTrue(User.objects.filter(pk=account.pk).exists())

    def assert_batch_denied(self, accounts, *, select_across=False):
        original = set(User.objects.values_list('pk', flat=True))
        data = {
            'action': 'delete_selected',
            ACTION_CHECKBOX_NAME: [account.pk for account in accounts],
            'select_across': '1' if select_across else '0',
        }
        preview = self.client.post(self.directory, {**data, 'index': '0'})
        self.assertTrue(preview.context['perms_lacking'])
        self.assertNotContains(preview, 'name="post"')
        self.assertEqual(self.client.post(self.directory, {**data, 'post': 'yes'}).status_code, 403)
        self.assertSetEqual(set(User.objects.values_list('pk', flat=True)), original)

    def test_admin_cannot_delete_self_even_with_another_admin(self):
        self.client.force_login(self.admin)
        self.assert_delete_denied(self.admin)
        other = User.objects.create_superuser(username='other')
        self.assert_delete_denied(self.admin)
        self.assert_batch_denied([self.admin, other, self.member])

    def test_staff_can_delete_only_members(self):
        self.client.force_login(self.staff)
        colleague = User.objects.create_user(username='colleague', is_staff=True)
        for account in (self.admin, self.non_staff_admin, self.staff, colleague):
            with self.subTest(account=account):
                self.assert_delete_denied(account)
        self.assert_batch_denied([self.member, self.admin])
        delete = reverse('admin:users_user_delete', args=[self.member.pk])
        self.assertContains(self.client.get(delete), 'name="post"')
        self.assertEqual(self.client.post(delete, {'post': 'yes'}).status_code, 302)
        self.assertFalse(User.objects.filter(pk=self.member.pk).exists())

    def test_select_across_checks_users_outside_explicit_selection(self):
        self.client.force_login(self.admin)
        self.assert_batch_denied([self.member], select_across=True)

    def test_bulk_confirmation_rechecks_promoted_members(self):
        self.client.force_login(self.staff)
        other = User.objects.create_user(username='other')
        data = {
            'action': 'delete_selected',
            ACTION_CHECKBOX_NAME: [self.member.pk, other.pk],
        }
        preview = self.client.post(self.directory, {**data, 'index': '0'})
        self.assertContains(preview, 'name="post"')
        other.is_staff = True
        other.save(update_fields=['is_staff'])
        self.assertEqual(self.client.post(self.directory, {**data, 'post': 'yes'}).status_code, 403)
        self.assertEqual(User.objects.filter(pk__in=[self.member.pk, other.pk]).count(), 2)

    def test_admin_can_delete_other_accounts_in_bulk(self):
        self.client.force_login(self.admin)
        other = User.objects.create_superuser(username='other')
        data = {
            'action': 'delete_selected',
            ACTION_CHECKBOX_NAME: [other.pk, self.member.pk],
        }
        preview = self.client.post(self.directory, {**data, 'index': '0'})
        self.assertContains(preview, 'name="post"')
        self.assertRedirects(self.client.post(self.directory, {**data, 'post': 'yes'}), self.directory)
        self.assertFalse(User.objects.filter(pk__in=[other.pk, self.member.pk]).exists())
        self.assertTrue(User.objects.filter(pk=self.admin.pk).exists())
