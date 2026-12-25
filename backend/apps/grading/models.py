"""GradingScheme, GradingVersion, and GradeRange models."""
from decimal import Decimal
import uuid
from django.db import models
from apps.academics.models import AcademicYear
from common.constants import GradingVersionStatus


class GradingScheme(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    academic_year = models.ForeignKey(
        AcademicYear, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='grading_schemes'
    )
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'grading_scheme'
        ordering = ['name']

    def __str__(self):
        return self.name


class GradingVersion(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    grading_scheme = models.ForeignKey(
        GradingScheme, on_delete=models.CASCADE, related_name='versions'
    )
    version_number = models.PositiveIntegerField(default=1)
    status = models.CharField(
        max_length=10,
        choices=GradingVersionStatus.CHOICES,
        default=GradingVersionStatus.DRAFT,
    )
    passing_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('35.00'),
    )
    require_all_subjects_pass = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'grading_version'
        unique_together = [('grading_scheme', 'version_number')]
        ordering = ['grading_scheme', '-version_number']
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    passing_percentage__gte=0,
                    passing_percentage__lte=100,
                ),
                name='grading_version_pass_pct_range',
            )
        ]

    def __str__(self):
        return f"{self.grading_scheme.name} v{self.version_number} ({self.status})"


class GradeRange(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    grading_version = models.ForeignKey(
        GradingVersion, on_delete=models.CASCADE, related_name='grade_ranges'
    )
    minimum_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    maximum_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    grade = models.CharField(max_length=5)
    grade_points = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    description = models.CharField(max_length=100, blank=True)

    class Meta:
        db_table = 'grading_grade_range'
        unique_together = [('grading_version', 'grade')]
        ordering = ['-minimum_percentage']
        constraints = [
            models.CheckConstraint(
                condition=models.Q(minimum_percentage__lt=models.F('maximum_percentage')),
                name='grade_range_min_lt_max',
            )
        ]

    def __str__(self):
        return (
            f"{self.grade}: {self.minimum_percentage}% – {self.maximum_percentage}%"
        )
