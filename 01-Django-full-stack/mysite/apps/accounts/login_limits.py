"""Share failed sign-in counts between the directory and Django admin."""

import logging

from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.utils.crypto import salted_hmac

logger = logging.getLogger(__name__)
MAX_FAILURES = 5
COOLDOWN = 15 * 60


def _record_failure(key):
    """Count failures in a 15-minute window and start the cooldown on the fifth."""
    if cache.add(key, 1, timeout=COOLDOWN):
        return 1
    try:
        count = cache.incr(key)
    except ValueError:
        # A successful login or expiration removed the counter between calls.
        cache.add(key, 1, timeout=COOLDOWN)
        return 1
    if count == MAX_FAILURES:
        cache.touch(key, timeout=COOLDOWN)
    return count


class LoginLimitMixin:
    """Throttle the cleaned username without exposing whether the account exists."""

    def clean(self):
        username = self.cleaned_data.get('username')
        if not username or not self.cleaned_data.get('password'):
            return super().clean()

        # Use the same normalized username as Django, never raw input in logs.
        identifier = salted_hmac('accounts.login', username, algorithm='sha256').hexdigest()
        key = f'login:{identifier}'
        if cache.get(key, 0) >= MAX_FAILURES:
            logger.warning('Sign-in blocked for account %s', identifier[:12])
            raise self.limit_error()
        try:
            cleaned = super().clean()
        except ValidationError as error:
            failures = _record_failure(key)
            logger.warning('Failed sign-in for account %s (attempt %d)', identifier[:12], failures)
            if failures >= MAX_FAILURES:
                raise self.limit_error() from error
            raise
        cache.delete(key)
        return cleaned

    @staticmethod
    def limit_error():
        return ValidationError('Too many failed attempts. Try again in 15 minutes.', code='login_limit')
