from rest_framework import serializers
from .models import SupplementaryExam, SupplementaryAttempt


class SupplementaryExamSerializer(serializers.ModelSerializer):
    original_exam_name = serializers.CharField(
        source='original_examination.name', read_only=True
    )
    supplementary_exam_name = serializers.CharField(
        source='supplementary_examination.name', read_only=True
    )

    class Meta:
        model = SupplementaryExam
        fields = [
            'id', 'original_examination', 'original_exam_name',
            'supplementary_examination', 'supplementary_exam_name',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class SupplementaryAttemptSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    subject_name = serializers.CharField(
        source='examination_subject.subject.name', read_only=True
    )

    class Meta:
        model = SupplementaryAttempt
        fields = [
            'id', 'student', 'student_name', 'examination_subject',
            'subject_name', 'attempt_number', 'mark', 'attempt_status',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']
