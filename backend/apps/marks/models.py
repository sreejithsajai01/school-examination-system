"""Mark, MarkAdjustment, and MarkHistory models."""
import uuid
from django.db import models
from django.conf import settings
from apps.examinations.models import ExaminationSubject
from apps.students.models import Student
from common.constants import AttendanceStatus, AdjustmentType


class Mark(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    examination_subject = models.ForeignKey(
        ExaminationSubject, on_delete=models.PROTECT, related_name='marks'
    )
    student = models.ForeignKey(
        Student, on_delete=models.PROTECT, related_name='marks'
    )
    original_marks = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True
    )
    attendance_status = models.CharField(
        max_length=10,
        choices=AttendanceStatus.CHOICES,
        default=AttendanceStatus.PRESENT,
    )
    attempt_number = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'marks_mark'
        unique_together = [('examination_subject', 'student', 'attempt_number')]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(original_marks__gte=0) | models.Q(original_marks__isnull=True),
                name='mark_original_marks_non_negative',
            )
        ]
        ordering = ['examination_subject', 'student__last_name']

    def __str__(self):
        return (
            f"{self.student.full_name} — "
            f"{self.examination_subject.subject.name}: "
            f"{self.original_marks}"
        )


class MarkAdjustment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    mark = models.ForeignKey(Mark, on_delete=models.CASCADE, related_name='adjustments')
    adjustment_type = models.CharField(max_length=15, choices=AdjustmentType.CHOICES)
    adjustment_marks = models.DecimalField(max_digits=6, decimal_places=2)
    reason = models.TextField()
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='approved_adjustments',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'marks_adjustment'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.adjustment_type}: {self.adjustment_marks} for {self.mark}"


class MarkHistory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    mark = models.ForeignKey(Mark, on_delete=models.CASCADE, related_name='history')
    previous_marks = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    updated_marks = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    previous_attendance = models.CharField(max_length=10, blank=True)
    updated_attendance = models.CharField(max_length=10, blank=True)
    reason = models.TextField()
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='mark_changes',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'marks_history'
        ordering = ['-created_at']

    def __str__(self):
        return f"History for {self.mark} at {self.created_at}"
