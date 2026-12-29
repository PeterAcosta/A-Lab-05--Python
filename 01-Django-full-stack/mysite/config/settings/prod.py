"""Production settings for Gunicorn behind a trusted HTTPS proxy."""

import os

from .base import *  # pylint: disable=W0614,W0401

DEBUG = False
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
ALLOWED_HOSTS = [host.strip() for host in os.environ["DJANGO_ALLOWED_HOSTS"].split(",") if host.strip()]

SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = int(os.environ.get("DJANGO_HSTS_SECONDS", "31536000"))

DATABASES["default"]["NAME"] = BASE_DIR.parent / "data" / "db.sqlite3"
DATABASES["default"]["CONN_MAX_AGE"] = 60
STATIC_ROOT = BASE_DIR.parent / "staticfiles"

# This CRUD has no outbound email. Keep the console backend in development only.
MAILERS = {}
