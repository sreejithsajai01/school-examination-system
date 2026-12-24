"""Student and StudentEnrollment models."""
import uuid
from django.db import models
from django.core.exceptions import ValidationError
from apps.academics.models import AcademicYear, Class, Section
from common.constants import StudentStatus, EnrollmentStatus, GenderChoices


class Student(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    admission_number = models.CharField(max_length=50, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=GenderChoices.CHOICES)
    guardian_name = models.CharField(max_length=200)
    guardian_contact = models.CharField(max_length=20)
    status = models.CharField(
        max_length=15,
        choices=StudentStatus.CHOICES,
        default=StudentStatus.ACTIVE,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'students_student'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.admission_number} - {self.full_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class StudentEnrollment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name='enrollments'
    )
    academic_year = models.ForeignKey(
        AcademicYear, on_delete=models.PROTECT, related_name='enrollments'
    )
    academic_class = models.ForeignKey(
        Class, on_delete=models.PROTECT, related_name='enrollments'
    )
    section = models.ForeignKey(
        Section, on_delete=models.PROTECT, related_name='enrollments'
    )
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    enrollment_status = models.CharField(
        max_length=15,
        choices=EnrollmentStatus.CHOICES,
        default=EnrollmentStatus.ACTIVE,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'students_enrollment'
        ordering = ['-start_date']
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'academic_year'],
                condition=models.Q(enrollment_status='ACTIVE'),
                name='unique_active_enrollment_per_student_per_year',
            )
        ]

    def __str__(self):
        return (
            f"{self.student.full_name} — "
            f"{self.academic_class.name}/{self.section.name} "
            f"({self.academic_year.name})"
        )

    def clean(self):
        # Validate section belongs to the right class
        if hasattr(self, 'section') and hasattr(self, 'academic_class'):
            if self.section.academic_class_id != self.academic_class_id:
                raise ValidationError('Section does not belong to the selected class.')
