from rest_framework import serializers
from .models import Examination, ExaminationSubject


class ExaminationSubjectSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    subject_code = serializers.CharField(source='subject.subject_code', read_only=True)

    class Meta:
        model = ExaminationSubject
        fields = [
            'id', 'examination', 'subject', 'subject_name', 'subject_code',
            'maximum_marks', 'passing_marks', 'examination_date', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class ExaminationSerializer(serializers.ModelSerializer):
    academic_year_name = serializers.CharField(source='academic_year.name', read_only=True)
    class_name = serializers.CharField(source='academic_class.name', read_only=True)
    examination_subjects = ExaminationSubjectSerializer(many=True, read_only=True)
    subject_count = serializers.SerializerMethodField()

    class Meta:
        model = Examination
        fields = [
            'id', 'name', 'academic_year', 'academic_year_name',
            'academic_class', 'class_name', 'examination_type',
            'start_date', 'end_date', 'status', 'subject_count',
            'examination_subjects', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_subject_count(self, obj):
        return obj.examination_subjects.count()


class ExaminationListSerializer(serializers.ModelSerializer):
    academic_year_name = serializers.CharField(source='academic_year.name', read_only=True)
    class_name = serializers.CharField(source='academic_class.name', read_only=True)
    subject_count = serializers.SerializerMethodField()

    class Meta:
        model = Examination
        fields = [
            'id', 'name', 'academic_year', 'academic_year_name',
            'academic_class', 'class_name', 'examination_type',
            'start_date', 'end_date', 'status', 'subject_count', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def get_subject_count(self, obj):
        return obj.examination_subjects.count()
