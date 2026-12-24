"""Academic Year, Class, and Section models."""
import uuid
from django.db import models
from common.constants import AcademicYearStatus


class AcademicYear(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=20, unique=True, help_text='e.g. 2024-2025')
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=AcademicYearStatus.CHOICES,
        default=AcademicYearStatus.INACTIVE,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'academics_academic_year'
        ordering = ['-start_date']

    def __str__(self):
        return self.name


class Class(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50, unique=True, help_text='e.g. Grade 8')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'academics_class'
        verbose_name = 'Class'
        verbose_name_plural = 'Classes'
        ordering = ['name']

    def __str__(self):
        return self.name


class Section(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    academic_class = models.ForeignKey(
        Class, on_delete=models.CASCADE, related_name='sections'
    )
    name = models.CharField(max_length=10, help_text='e.g. A, B, C')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'academics_section'
        unique_together = [('academic_class', 'name')]
        ordering = ['academic_class__name', 'name']

    def __str__(self):
        return f"{self.academic_class.name} - {self.name}"
