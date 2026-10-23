"""Helpers for storing safe, immutable snapshots of application changes."""

from datetime import date, datetime
from decimal import Decimal

from .models import AuditEvent


SENSITIVE_FIELDS = {"password", "last_login", "secret"}


def _json_value(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    return value


def snapshot(instance):
    """Return model values without storing passwords, TOTP secrets, or tokens."""
    values = {}
    for field in instance._meta.concrete_fields:
        if field.name in SENSITIVE_FIELDS or field.attname in SENSITIVE_FIELDS:
            continue
        values[field.attname] = _json_value(getattr(instance, field.attname))
    return values


def record_audit(
    *, actor, action, instance=None, before=None, reason="", object_type=None,
    object_id=None, object_label=None, after=None,
):
    """Write one audit row; callers should include it in the changed transaction."""
    if instance is not None:
        object_type = object_type or instance._meta.verbose_name.title()
        object_id = str(instance.pk) if instance.pk is not None else ""
        if not object_label:
            try:
                object_label = str(instance)
            except (TypeError, ValueError):
                object_label = ""
            object_label = object_label or f"{object_type} #{object_id or 'new'}"
        if action == "deleted" and before is None:
            before = snapshot(instance)
        elif action in {"created", "updated"} and after is None:
            after = snapshot(instance)

    if action in {"login", "login_failed", "logout", "security"}:
        changes = {}
    elif action in {"created", "deleted"}:
        changes = {"after" if action == "created" else "before": after if action == "created" else before}
    elif before is not None or after is not None:
        changes = {"before": before or {}, "after": after or {}}
    else:
        changes = {}

    return AuditEvent.objects.create(
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        actor_username=(actor.get_username() if getattr(actor, "is_authenticated", False) else "Anonymous")[:150],
        action=action,
        object_type=(object_type or "Application")[:80],
        object_id=str(object_id or "")[:80],
        object_label=(object_label or "")[:255],
        changes=changes,
        reason=reason,
    )
