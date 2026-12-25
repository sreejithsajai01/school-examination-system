"""Audit logging service."""
import logging
from datetime import date, datetime, time
from decimal import Decimal
from uuid import UUID

from common.utils import get_client_ip
from .models import AuditLog

logger = logging.getLogger(__name__)


def _json_safe(value):
    """Convert model field values into JSON-serializable primitives."""
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [_json_safe(item) for item in value]
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, UUID):
        return str(value)
    return value


class AuditService:

    @staticmethod
    def snapshot(instance, fields=None) -> dict:
        """Build a JSON-safe field snapshot of a model instance."""
        data = {}
        for field in instance._meta.concrete_fields:
            if fields is not None and field.name not in fields:
                continue
            value = getattr(instance, field.attname)
            if value is not None:
                data[field.name] = _json_safe(value)
        return data

    @staticmethod
    def _log_fields(
        user,
        action: str,
        entity_type: str,
        entity_id: str,
        old_data=None,
        new_data=None,
        reason: str = '',
        request=None,
    ) -> dict:
        return {
            'user': user if getattr(user, 'is_authenticated', False) else None,
            'action': action,
            'entity_type': entity_type,
            'entity_id': str(entity_id),
            'old_data': _json_safe(old_data) if old_data is not None else None,
            'new_data': _json_safe(new_data) if new_data is not None else None,
            'reason': reason,
            'ip_address': get_client_ip(request) if request else None,
        }

    @staticmethod
    def log(
        user,
        action: str,
        entity_type: str,
        entity_id: str,
        old_data=None,
        new_data=None,
        reason: str = '',
        request=None,
    ) -> AuditLog:
        return AuditLog.objects.create(**AuditService._log_fields(
            user, action, entity_type, entity_id, old_data, new_data, reason, request,
        ))

    @staticmethod
    def log_many(entries: list) -> list:
        """Create multiple audit logs in a single bulk insert."""
        if not entries:
            return []
        logs = [
            AuditLog(**AuditService._log_fields(**entry))
            for entry in entries
        ]
        AuditLog.objects.bulk_create(logs)
        return logs

    @staticmethod
    def log_many_safe(entries: list) -> list:
        try:
            return AuditService.log_many(entries)
        except Exception:
            logger.exception('Failed to create audit logs.')
            return []

    @staticmethod
    def log_safe(*args, **kwargs):
        """Create an audit log without breaking the business operation."""
        try:
            return AuditService.log(*args, **kwargs)
        except Exception:
            logger.exception('Failed to create audit log.')
            return None
