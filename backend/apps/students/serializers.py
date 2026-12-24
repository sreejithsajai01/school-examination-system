from rest_framework import serializers
from .models import Student, StudentEnrollment


class StudentEnrollmentSerializer(serializers.ModelSerializer):
    academic_year_name = serializers.CharField(source='academic_year.name', read_only=True)
    class_name = serializers.CharField(source='academic_class.name', read_only=True)
    section_name = serializers.CharField(source='section.name', read_only=True)

    class Meta:
        model = StudentEnrollment
        fields = [
            'id', 'student', 'academic_year', 'academic_year_name',
            'academic_class', 'class_name', 'section', 'section_name',
            'start_date', 'end_date', 'enrollment_status', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class StudentSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    current_enrollment = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = [
            'id', 'admission_number', 'first_name', 'last_name', 'full_name',
            'date_of_birth', 'gender', 'guardian_name', 'guardian_contact',
            'status', 'current_enrollment', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_current_enrollment(self, obj):
        enrollments = list(obj.enrollments.all())
        enrollment = next(
            (e for e in enrollments if e.enrollment_status == 'ACTIVE'),
            None,
        )
        if enrollment:
            return StudentEnrollmentSerializer(enrollment).data
        return None


class StudentListSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    current_enrollment = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = [
            'id', 'admission_number', 'first_name', 'last_name', 'full_name',
            'gender', 'status', 'current_enrollment', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def get_current_enrollment(self, obj):
        enrollments = list(obj.enrollments.all())
        enrollment = next(
            (e for e in enrollments if e.enrollment_status == 'ACTIVE'),
            None,
        )
        if enrollment:
            return StudentEnrollmentSerializer(enrollment).data
        return None


class TransferStudentSerializer(serializers.Serializer):
    new_class = serializers.UUIDField()
    new_section = serializers.UUIDField()
    academic_year = serializers.UUIDField()
    transfer_date = serializers.DateField()
