"""Apply the same sign-in limit while retaining Django's staff-only check."""

from django.contrib import admin
from django.contrib.admin.forms import AdminAuthenticationForm

from .login_limits import LoginLimitMixin


class AdminSignInForm(LoginLimitMixin, AdminAuthenticationForm):
    """Share the directory's login counter with the admin site."""


admin.site.login_form = AdminSignInForm
