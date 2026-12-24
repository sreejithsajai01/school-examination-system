"""Examination and ExaminationSubject models."""
import uuid
from django.db import models
from apps.academics.models import AcademicYear, Class
from apps.subjects.models import Subject
from common.constants import ExaminationType, ExaminationStatus


class Examination(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    academic_year = models.ForeignKey(
        AcademicYear, on_delete=models.PROTECT, related_name='examinations'
    )
    academic_class = models.ForeignKey(
        Class, on_delete=models.PROTECT, related_name='examinations'
    )
    examination_type = models.CharField(
        max_length=20,
        choices=ExaminationType.CHOICES,
        default=ExaminationType.UNIT_TEST,
    )
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(
        max_length=15,
        choices=ExaminationStatus.CHOICES,
        default=ExaminationStatus.DRAFT,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'examinations_examination'
        ordering = ['-start_date']

    def __str__(self):
        return f"{self.name} ({self.academic_year.name})"


class ExaminationSubject(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    examination = models.ForeignKey(
        Examination, on_delete=models.CASCADE, related_name='examination_subjects'
    )
    subject = models.ForeignKey(
        Subject, on_delete=models.PROTECT, related_name='examination_subjects'
    )
    maximum_marks = models.DecimalField(max_digits=6, decimal_places=2)
    passing_marks = models.DecimalField(max_digits=6, decimal_places=2)
    examination_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'examinations_exam_subject'
        unique_together = [('examination', 'subject')]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(maximum_marks__gt=0),
                name='exam_subject_max_marks_positive',
            ),
            models.CheckConstraint(
                condition=models.Q(passing_marks__lte=models.F('maximum_marks')),
                name='exam_subject_pass_lte_max',
            ),
        ]

    def __str__(self):
        return f"{self.examination.name} — {self.subject.name}"
