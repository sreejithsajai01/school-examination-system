from rest_framework import serializers
from .models import ResultPublication, StudentResult, ResultSubjectDetail


class ResultSubjectDetailSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    subject_code = serializers.CharField(source='subject.subject_code', read_only=True)

    class Meta:
        model = ResultSubjectDetail
        fields = [
            'id', 'subject', 'subject_name', 'subject_code',
            'examination_subject', 'original_marks', 'adjustment_marks',
            'obtained_marks', 'maximum_marks', 'percentage', 'grade',
            'attendance_status',
        ]


class StudentResultSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    admission_number = serializers.CharField(source='student.admission_number', read_only=True)
    subject_details = ResultSubjectDetailSerializer(many=True, read_only=True)
    examination_name = serializers.CharField(
        source='result_publication.examination.name', read_only=True
    )

    class Meta:
        model = StudentResult
        fields = [
            'id', 'result_publication', 'examination_name',
            'student', 'student_name', 'admission_number',
            'total_marks', 'maximum_marks', 'percentage',
            'overall_grade', 'result_status', 'subject_details',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class StudentResultListSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    admission_number = serializers.CharField(source='student.admission_number', read_only=True)

    class Meta:
        model = StudentResult
        fields = [
            'id', 'student', 'student_name', 'admission_number',
            'total_marks', 'maximum_marks', 'percentage',
            'overall_grade', 'result_status', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class ResultPublicationSerializer(serializers.ModelSerializer):
    examination_name = serializers.CharField(source='examination.name', read_only=True)
    grading_version_name = serializers.CharField(
        source='grading_version.grading_scheme.name', read_only=True
    )
    published_by_username = serializers.CharField(
        source='published_by.username', read_only=True
    )
    student_count = serializers.SerializerMethodField()

    class Meta:
        model = ResultPublication
        fields = [
            'id', 'examination', 'examination_name',
            'grading_version', 'grading_version_name',
            'version_number', 'publication_status',
            'published_by', 'published_by_username',
            'published_at', 'student_count', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def get_student_count(self, obj):
        return obj.student_results.count()


class CalculatePreviewSerializer(serializers.Serializer):
    examination_id = serializers.UUIDField()
    grading_version_id = serializers.UUIDField()


class PublishSerializer(serializers.Serializer):
    examination_id = serializers.UUIDField()
    grading_version_id = serializers.UUIDField()


class RecalculateSerializer(serializers.Serializer):
    grading_version_id = serializers.UUIDField()
