"""
Development settings:

Extends 'base.py' with options intended for local development only:
Never use this module in staging or production.
"""

import os

from .base import *  # pylint: disable=W0614,W0401

DEBUG = True
SECRET_KEY = 'django-insecure-development-only--CHANGE-ME-!!--_+&!$#@!$%&^*()'  # at least 50 random characters.
ALLOWED_HOSTS = ['localhost', '127.0.0.1']
ALLOW_REGISTRATION = os.environ.get('DJANGO_ALLOW_REGISTRATION', 'true').strip().lower() in ('true', '1', 'yes', 'on')

# Only development installs the test data generator and its dependency.
INSTALLED_APPS = [*INSTALLED_APPS, 'apps.faker.apps.FakerConfig']
FAKER_DIRECTORY_URL = 'users:user_list'
