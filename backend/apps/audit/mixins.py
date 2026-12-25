"""Reusable mixins for audit logging in API viewsets."""
from .services import AuditService


class AuditCRUDMixin:
    """Log create/update/delete actions for a ModelViewSet.

    Subclasses can override ``audit_entity_type`` or rely on the model class
    name. ``audit_fields`` optionally restricts the snapshotted fields.
    """

    audit_entity_type = None
    audit_fields = None

    def _audit_entity(self, instance) -> str:
        return self.audit_entity_type or instance.__class__.__name__

    def perform_create(self, serializer):
        instance = serializer.save()
        AuditService.log_safe(
            user=self.request.user,
            action='CREATE',
            entity_type=self._audit_entity(instance),
            entity_id=str(instance.pk),
            new_data=AuditService.snapshot(instance, self.audit_fields),
            request=self.request,
        )
        return instance

    def perform_update(self, serializer):
        old_data = AuditService.snapshot(serializer.instance, self.audit_fields)
        instance = serializer.save()
        AuditService.log_safe(
            user=self.request.user,
            action='UPDATE',
            entity_type=self._audit_entity(instance),
            entity_id=str(instance.pk),
            old_data=old_data,
            new_data=AuditService.snapshot(instance, self.audit_fields),
            request=self.request,
        )
        return instance

    def perform_destroy(self, instance):
        old_data = AuditService.snapshot(instance, self.audit_fields)
        entity_type = self._audit_entity(instance)
        entity_id = str(instance.pk)
        instance.delete()
        AuditService.log_safe(
            user=self.request.user,
            action='DELETE',
            entity_type=entity_type,
            entity_id=entity_id,
            old_data=old_data,
            request=self.request,
        )
