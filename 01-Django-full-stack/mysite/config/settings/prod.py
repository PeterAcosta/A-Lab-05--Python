"""Production settings for Gunicorn behind a trusted HTTPS proxy."""

import os

from .base import *  # pylint: disable=W0614,W0401

DEBUG = False
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
ALLOWED_HOSTS = [host.strip() for host in os.environ["DJANGO_ALLOWED_HOSTS"].split(",") if host.strip()]
ALLOW_REGISTRATION = os.environ.get('DJANGO_ALLOW_REGISTRATION', 'false').strip().lower() in ('true', '1', 'yes', 'on')

SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
# Keep HTTPS cookies separate from runserver on the same local host.
SESSION_COOKIE_NAME = "crud_prod_sessionid"
CSRF_COOKIE_NAME = "crud_prod_csrftoken"
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = int(os.environ.get("DJANGO_HSTS_SECONDS", "31536000"))

DATABASES["default"]["CONN_MAX_AGE"] = 60
STATIC_ROOT = BASE_DIR.parent / "staticfiles"

# Email is intentionally disabled.
MAILERS = {}
SILENCED_SYSTEM_CHECKS = ["mail.W001"]
