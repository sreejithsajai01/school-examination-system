from rest_framework import serializers
from .models import GradingScheme, GradingVersion, GradeRange


class GradeRangeSerializer(serializers.ModelSerializer):
    class Meta:
        model = GradeRange
        fields = [
            'id', 'grading_version', 'minimum_percentage', 'maximum_percentage',
            'grade', 'grade_points', 'description',
        ]
        read_only_fields = ['id']


class GradingVersionSerializer(serializers.ModelSerializer):
    grade_ranges = GradeRangeSerializer(many=True, read_only=True)
    scheme_name = serializers.CharField(source='grading_scheme.name', read_only=True)

    class Meta:
        model = GradingVersion
        fields = [
            'id', 'grading_scheme', 'scheme_name', 'version_number',
            'status', 'passing_percentage', 'require_all_subjects_pass',
            'grade_ranges', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def validate_passing_percentage(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError(
                'Passing percentage must be between 0 and 100.'
            )
        return value


class GradingSchemeSerializer(serializers.ModelSerializer):
    versions = GradingVersionSerializer(many=True, read_only=True)
    academic_year_name = serializers.CharField(source='academic_year.name', read_only=True)

    class Meta:
        model = GradingScheme
        fields = [
            'id', 'name', 'academic_year', 'academic_year_name',
            'description', 'versions', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']
