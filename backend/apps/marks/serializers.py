from rest_framework import serializers
from .models import Mark, MarkAdjustment, MarkHistory


class MarkAdjustmentSerializer(serializers.ModelSerializer):
    approved_by_username = serializers.CharField(
        source='approved_by.username', read_only=True
    )

    class Meta:
        model = MarkAdjustment
        fields = [
            'id', 'mark', 'adjustment_type', 'adjustment_marks',
            'reason', 'approved_by', 'approved_by_username', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class MarkHistorySerializer(serializers.ModelSerializer):
    changed_by_username = serializers.CharField(
        source='changed_by.username', read_only=True
    )

    class Meta:
        model = MarkHistory
        fields = [
            'id', 'previous_marks', 'updated_marks',
            'previous_attendance', 'updated_attendance',
            'reason', 'changed_by', 'changed_by_username', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class MarkSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    subject_name = serializers.CharField(
        source='examination_subject.subject.name', read_only=True
    )
    maximum_marks = serializers.DecimalField(
        source='examination_subject.maximum_marks',
        max_digits=6, decimal_places=2, read_only=True
    )
    adjustments = MarkAdjustmentSerializer(many=True, read_only=True)

    class Meta:
        model = Mark
        fields = [
            'id', 'examination_subject', 'student', 'student_name',
            'subject_name', 'maximum_marks', 'original_marks',
            'attendance_status', 'attempt_number', 'adjustments',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class BulkMarkEntryItemSerializer(serializers.Serializer):
    examination_subject = serializers.UUIDField()
    student = serializers.UUIDField()
    original_marks = serializers.DecimalField(
        max_digits=6, decimal_places=2, allow_null=True, required=False
    )
    attendance_status = serializers.ChoiceField(
        choices=['PRESENT', 'ABSENT', 'EXEMPTED'], default='PRESENT'
    )
    attempt_number = serializers.IntegerField(default=1, min_value=1)


class BulkMarkEntrySerializer(serializers.Serializer):
    marks = BulkMarkEntryItemSerializer(many=True)


class GraceMarkSerializer(serializers.Serializer):
    grace_marks = serializers.DecimalField(max_digits=6, decimal_places=2)
    reason = serializers.CharField()


class MarkCorrectionSerializer(serializers.Serializer):
    new_marks = serializers.DecimalField(max_digits=6, decimal_places=2)
    reason = serializers.CharField()
