"""Audit logging service."""
from common.utils import get_client_ip
from .models import AuditLog


class AuditService:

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
        ip = get_client_ip(request) if request else None
        return AuditLog.objects.create(
            user=user,
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id),
            old_data=old_data,
            new_data=new_data,
            reason=reason,
            ip_address=ip,
        )
