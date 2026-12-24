from rest_framework import serializers
from .models import Subject, ClassSubject


class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = ['id', 'name', 'subject_code', 'description', 'created_at']
        read_only_fields = ['id', 'created_at']


class ClassSubjectSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    subject_code = serializers.CharField(source='subject.subject_code', read_only=True)
    class_name = serializers.CharField(source='academic_class.name', read_only=True)

    class Meta:
        model = ClassSubject
        fields = ['id', 'academic_class', 'class_name', 'subject', 'subject_name',
                  'subject_code', 'created_at']
        read_only_fields = ['id', 'created_at']
