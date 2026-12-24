from rest_framework import serializers
from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = AuditLog
        fields = [
            'id', 'user', 'username', 'action', 'entity_type', 'entity_id',
            'old_data', 'new_data', 'reason', 'ip_address', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']
