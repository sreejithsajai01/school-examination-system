"""Serializers for the academics app."""
from rest_framework import serializers
from .models import AcademicYear, Class, Section


class AcademicYearSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicYear
        fields = ['id', 'name', 'start_date', 'end_date', 'status', 'created_at']
        read_only_fields = ['id', 'created_at']


class ClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = Class
        fields = ['id', 'name', 'created_at']
        read_only_fields = ['id', 'created_at']


class SectionSerializer(serializers.ModelSerializer):
    academic_class_name = serializers.CharField(source='academic_class.name', read_only=True)

    class Meta:
        model = Section
        fields = ['id', 'academic_class', 'academic_class_name', 'name', 'created_at']
        read_only_fields = ['id', 'created_at']
