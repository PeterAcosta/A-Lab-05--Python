"""Role selection and access control in the user directory."""

from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from .models import User


class UserRoleTests(TestCase):
    """Check role-based navigation and who can assign roles."""

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser(username='admin', email='admin@example.org')
        cls.non_staff_admin = User.objects.create_user(username='non-staff-admin', is_superuser=True)
        cls.staff = User.objects.create_user(username='staff', is_staff=True)
        cls.member = User.objects.create_user(username='member')
        cls.profile = {'username': 'target', 'email': 'target@example.org'}
        cls.target = User.objects.create_user(**cls.profile, is_active=False)
        cls.edit = reverse('users:user_update', args=[cls.target.pk])
        cls.detail = reverse('users:user_detail', args=[cls.target.pk])
        cls.change_user = Permission.objects.get_by_natural_key('change_user', 'users', 'user')

    def test_sidebar_shows_the_signed_in_users_role_on_another_profile(self):
        for operator, role in ((self.admin, 'Administrator'), (self.staff, 'Staff'), (self.member, 'Member')):
            with self.subTest(operator=operator):
                self.client.force_login(operator)
                response = self.client.get(self.detail)
                footer = response.text.partition('class="sidebar-footer"')[2].partition('</aside>')[0]
                profile = reverse('users:user_detail', args=[operator.pk])
                self.assertIn(f'href="{profile}"', footer)
                self.assertIn(f'@{operator.username}', footer)
                self.assertIn(role, footer)
                self.assertNotIn(f'@{self.target.username}', footer)

    def test_directory_shows_django_admin_link_only_to_users_with_admin_access(self):
        directory = reverse('users:user_list')
        admin_link = f'href="{reverse("admin:index")}"'
        for operator, visible in ((self.admin, True), (self.staff, True), (self.member, False), (self.non_staff_admin, False)):
            with self.subTest(operator=operator):
                self.client.force_login(operator)
                response = self.client.get(directory)
                self.assertContains(response, admin_link, count=int(visible))
                if visible:
                    footer = response.text.partition('class="sidebar-footer"')[2].partition('</aside>')[0]
                    self.assertIn(admin_link, footer)

    def test_admin_can_change_roles_without_reactivating_an_account(self):
        self.client.force_login(self.admin)
        self.assertNotContains(self.client.get(reverse('users:user_create')), 'name="role"')
        self.assertContains(self.client.get(self.edit), 'name="role"')
        for role, superuser, staff in [('admin', True, True), ('staff', False, True), ('member', False, False)]:
            with self.subTest(role=role):
                response = self.client.post(self.edit, {**self.profile, 'role': role})
                self.assertRedirects(response, self.detail)
                self.target.refresh_from_db()
                self.assertEqual((self.target.is_superuser, self.target.is_staff), (superuser, staff))
                self.assertFalse(self.target.is_active)
                self.assertEqual(self.client.get(self.edit).context['form']['role'].value(), role)

    def test_admin_can_change_staff_role_and_status_together(self):
        """An administrator can demote and deactivate a staff account in one edit."""
        self.client.force_login(self.admin)
        edit = reverse('users:user_update', args=[self.staff.pk])
        page = self.client.get(edit)
        self.assertContains(page, 'name="role"')
        self.assertContains(page, 'name="status"')

        data = {'username': self.staff.username, 'email': 'staff@example.org', 'role': 'member', 'status': 'inactive'}
        self.assertRedirects(self.client.post(edit, data), reverse('users:user_detail', args=[self.staff.pk]))
        self.staff.refresh_from_db()
        self.assertFalse(self.staff.is_staff)
        self.assertFalse(self.staff.is_superuser)
        self.assertFalse(self.staff.is_active)

    def test_invalid_role_prevents_all_changes(self):
        self.client.force_login(self.admin)
        data = {**self.profile, 'role': 'unknown', 'status': 'active', 'first_name': 'Changed'}
        response = self.client.post(self.edit, data)
        self.assertTrue(response.context['form'].has_error('role'))
        self.target.refresh_from_db()
        self.assertEqual(self.target.first_name, '')
        self.assertFalse(self.target.is_active)

    def test_admin_cannot_demote_own_account(self):
        self.client.force_login(self.admin)
        url = reverse('users:user_update', args=[self.admin.pk])
        self.assertNotContains(self.client.get(url), 'name="role"')
        data = {'username': self.admin.username, 'email': self.admin.email, 'role': 'member'}
        self.client.post(url, data)
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_staff)
        self.assertTrue(self.admin.is_superuser)

    def test_last_admin_with_panel_access_cannot_be_demoted(self):
        self.client.force_login(self.non_staff_admin)
        url = reverse('users:user_update', args=[self.admin.pk])
        data = {'username': self.admin.username, 'email': 'updated@example.org', 'status': 'active'}
        for role in ('staff', 'member'):
            with self.subTest(role=role):
                response = self.client.post(url, {**data, 'role': role})
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context['form'].has_error('role', 'last_active_admin'))
                self.admin.refresh_from_db()
                self.assertTrue(self.admin.is_superuser)
                self.assertTrue(self.admin.is_staff)
                self.assertEqual(self.admin.email, 'admin@example.org')
        self.assertNotContains(self.client.get(url), 'name="role"')
        self.assertRedirects(self.client.post(url, data), reverse('users:user_detail', args=[self.admin.pk]))

    def test_open_form_rechecks_admin_access_before_changing_role(self):
        backup = User.objects.create_superuser(username='backup')
        self.client.force_login(self.non_staff_admin)
        url = reverse('users:user_update', args=[self.admin.pk])
        self.assertContains(self.client.get(url), 'name="role"')
        backup.is_active = False
        backup.save(update_fields=['is_active'])
        data = {'username': self.admin.username, 'email': 'admin@example.org', 'role': 'staff'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].has_error('role', 'last_active_admin'))
        backup.is_active = True
        backup.save(update_fields=['is_active'])
        self.assertRedirects(self.client.post(url, data), reverse('users:user_detail', args=[self.admin.pk]))
        self.admin.refresh_from_db()
        self.assertFalse(self.admin.is_superuser)
        self.assertTrue(self.admin.is_staff)

    def test_profile_edit_permission_excludes_other_privileged_accounts(self):
        colleague = User.objects.create_user(username='colleague', is_staff=True)
        for operator in (self.staff, self.member):
            operator.user_permissions.add(self.change_user)
            self.client.force_login(operator)
            directory = self.client.get(reverse('users:user_list'))
            for target in (colleague, self.admin, self.non_staff_admin):
                with self.subTest(operator=operator, target=target):
                    edit = reverse('users:user_update', args=[target.pk])
                    detail = reverse('users:user_detail', args=[target.pk])
                    self.assertNotContains(directory, f'href="{edit}"')
                    self.assertNotContains(self.client.get(detail), f'href="{edit}"')
                    self.assertEqual(self.client.get(edit).status_code, 403)
                    original_email = target.email
                    data = {'username': target.username, 'email': 'changed@example.org'}
                    self.assertEqual(self.client.post(edit, data).status_code, 403)
                    target.refresh_from_db()
                    self.assertEqual(target.email, original_email)

    def test_member_with_change_permission_cannot_edit_other_members(self):
        active_member = User.objects.create_user(username='active-member')
        self.member.user_permissions.add(self.change_user)
        self.client.force_login(self.member)
        directory = self.client.get(reverse('users:user_list'))
        for target in (active_member, self.target):
            with self.subTest(active=target.is_active):
                edit = reverse('users:user_update', args=[target.pk])
                detail = reverse('users:user_detail', args=[target.pk])
                self.assertEqual(self.client.get(edit).status_code, 403)
                original_profile = target.email, target.is_active
                data = {'username': target.username, 'email': 'changed@example.org', 'status': 'inactive'}
                self.assertEqual(self.client.post(edit, data).status_code, 403)
                self.assertNotContains(directory, f'href="{edit}"')
                self.assertNotContains(self.client.get(detail), f'href="{edit}"')
                target.refresh_from_db()
                self.assertEqual((target.email, target.is_active), original_profile)

    def test_staff_can_edit_their_own_profile_without_changing_access(self):
        self.client.force_login(self.staff)
        detail = reverse('users:user_detail', args=[self.staff.pk])
        edit = reverse('users:user_update', args=[self.staff.pk])
        self.assertContains(self.client.get(reverse('users:user_list')), 'aria-label="Edit staff"')
        self.assertContains(self.client.get(detail), 'Edit user')
        page = self.client.get(edit)
        heading = page.text.partition('<div class="user-title">')[2].partition('</div>')[0]
        self.assertIn('class="role role-staff"', heading)
        self.assertIn('Staff', heading)
        self.assertContains(page, 'id="change-password"')
        profile = {'username': 'eva', 'email': 'eva@example.org', 'first_name': 'Eva', 'last_name': 'Costa'}
        self.assertEqual(set(page.context['form'].fields), set(profile))

        data = {**profile, 'role': 'admin', 'status': 'inactive', 'is_staff': False, 'is_superuser': True, 'is_active': False}
        self.assertRedirects(self.client.post(edit, data), detail)
        self.staff.refresh_from_db()
        for field, value in profile.items():
            self.assertEqual(getattr(self.staff, field), value)
        self.assertTrue(self.staff.is_active)
        self.assertTrue(self.staff.is_staff)
        self.assertFalse(self.staff.is_superuser)

    def test_staff_cannot_grant_roles_with_or_without_profile_access(self):
        for can_edit_profile in (False, True):
            with self.subTest(can_edit_profile=can_edit_profile):
                if can_edit_profile:
                    self.staff.user_permissions.add(self.change_user)
                self.client.force_login(self.staff)
                self.assertNotContains(self.client.get(self.edit), 'name="role"')
                data = {
                    **self.profile, 'first_name': self.staff.username, 'status': 'active',
                    'role': 'admin', 'is_superuser': True, 'is_staff': True,
                }
                self.assertRedirects(self.client.post(self.edit, data), self.detail)
                self.target.refresh_from_db()
                self.assertFalse(self.target.is_superuser)
                self.assertFalse(self.target.is_staff)
                self.assertEqual(self.target.first_name, self.staff.username if can_edit_profile else '')
