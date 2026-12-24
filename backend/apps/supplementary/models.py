"""Supplementary examination models."""
import uuid
from django.db import models
from apps.examinations.models import Examination, ExaminationSubject
from apps.students.models import Student
from apps.marks.models import Mark
from common.constants import SupplementaryAttemptStatus


class SupplementaryExam(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    original_examination = models.ForeignKey(
        Examination,
        on_delete=models.PROTECT,
        related_name='supplementary_exams_as_original',
    )
    supplementary_examination = models.ForeignKey(
        Examination,
        on_delete=models.PROTECT,
        related_name='supplementary_exams_as_supplementary',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'supplementary_exam'
        ordering = ['-created_at']

    def __str__(self):
        return (
            f"Supp: {self.supplementary_examination.name} "
            f"← {self.original_examination.name}"
        )


class SupplementaryAttempt(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(
        Student, on_delete=models.PROTECT, related_name='supplementary_attempts'
    )
    examination_subject = models.ForeignKey(
        ExaminationSubject, on_delete=models.PROTECT, related_name='supplementary_attempts'
    )
    attempt_number = models.PositiveIntegerField(default=2)
    mark = models.ForeignKey(
        Mark, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='supplementary_attempts'
    )
    attempt_status = models.CharField(
        max_length=15,
        choices=SupplementaryAttemptStatus.CHOICES,
        default=SupplementaryAttemptStatus.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'supplementary_attempt'
        ordering = ['-created_at']

    def __str__(self):
        return (
            f"{self.student.full_name} — "
            f"{self.examination_subject.subject.name} "
            f"(Attempt {self.attempt_number})"
        )
