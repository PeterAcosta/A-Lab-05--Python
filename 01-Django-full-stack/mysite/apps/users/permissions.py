"""Rules for managing individual directory accounts."""

from .models import User


def _is_member(account):
    return not account.is_staff and not account.is_superuser


def _can_manage_other_user(operator, account, permission):
    """Only staff may use delegated permissions, and only on members."""
    return operator.is_superuser or (
        operator.is_staff and _is_member(account) and operator.has_perm(permission)
    )


def is_last_active_admin(account, *, lock=False):
    """Keep an active administrator with access to the same admin surfaces."""
    if not (account.is_active and account.is_superuser):
        return False
    others = User.objects.filter(is_active=True, is_superuser=True).exclude(pk=account.pk)
    if account.is_staff:
        # A superuser without the staff flag cannot access Django admin.
        others = others.filter(is_staff=True)
    if lock:
        others = others.select_for_update()
    return not others.exists()


def can_change_status(operator, account):
    """Administrators manage every account. Staff manage members only."""
    if not operator.is_authenticated or not operator.is_active:
        return False
    return operator.is_superuser or (operator.is_staff and _is_member(account))


def can_change_role(operator, account):
    """Only an active administrator can assign another account's role."""
    return operator.is_authenticated and operator.is_active and operator.is_superuser and operator.pk != account.pk


def can_edit_profile(operator, account):
    """Members can edit only their own profile, regardless of permissions."""
    if not operator.is_authenticated or not operator.is_active:
        return False
    return operator.pk == account.pk or _can_manage_other_user(operator, account, 'users.change_user')


def can_edit_user(operator, account):
    """Allow status-only edits without granting permission to edit profiles."""
    return can_edit_profile(operator, account) or can_change_status(operator, account)


def can_delete_user(operator, account, *, lock=False):
    """Only members can delete themselves. Protect the last active administrator."""
    if not operator.is_authenticated or not operator.is_active:
        return False
    if operator.pk == account.pk:
        return _is_member(operator) and _is_member(account) and account.is_active
    return _can_manage_other_user(operator, account, 'users.delete_user') and not is_last_active_admin(account, lock=lock)
