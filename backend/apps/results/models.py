"""Result models: ResultPublication, StudentResult, ResultSubjectDetail."""
import uuid
from django.db import models
from django.conf import settings
from apps.examinations.models import Examination, ExaminationSubject
from apps.students.models import Student
from apps.grading.models import GradingVersion
from apps.subjects.models import Subject
from common.constants import PublicationStatus, ResultStatus, AttendanceStatus


class ResultPublication(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    examination = models.ForeignKey(
        Examination, on_delete=models.PROTECT, related_name='result_publications'
    )
    grading_version = models.ForeignKey(
        GradingVersion, on_delete=models.PROTECT, related_name='result_publications'
    )
    version_number = models.PositiveIntegerField(default=1)
    publication_status = models.CharField(
        max_length=30,
        choices=PublicationStatus.CHOICES,
        default=PublicationStatus.DRAFT,
    )
    published_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='published_results',
    )
    published_at = models.DateTimeField(null=True, blank=True)
    supersedes_publication = models.ForeignKey(
        'self', null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='superseded_by',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'results_publication'
        unique_together = [('examination', 'version_number')]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.examination.name} — v{self.version_number} ({self.publication_status})"


class StudentResult(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    result_publication = models.ForeignKey(
        ResultPublication, on_delete=models.CASCADE, related_name='student_results'
    )
    student = models.ForeignKey(
        Student, on_delete=models.PROTECT, related_name='results'
    )
    total_marks = models.DecimalField(max_digits=8, decimal_places=2)
    maximum_marks = models.DecimalField(max_digits=8, decimal_places=2)
    percentage = models.DecimalField(max_digits=5, decimal_places=2)
    overall_grade = models.CharField(max_length=5)
    result_status = models.CharField(
        max_length=15,
        choices=ResultStatus.CHOICES,
        default=ResultStatus.INCOMPLETE,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'results_student_result'
        unique_together = [('result_publication', 'student')]
        ordering = ['student__last_name']

    def __str__(self):
        return f"{self.student.full_name} — {self.result_status} ({self.percentage}%)"


class ResultSubjectDetail(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student_result = models.ForeignKey(
        StudentResult, on_delete=models.CASCADE, related_name='subject_details'
    )
    subject = models.ForeignKey(
        Subject, on_delete=models.PROTECT, related_name='result_details'
    )
    examination_subject = models.ForeignKey(
        ExaminationSubject, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='result_details'
    )
    original_marks = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    adjustment_marks = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    obtained_marks = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    maximum_marks = models.DecimalField(max_digits=6, decimal_places=2)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    grade = models.CharField(max_length=5)
    attendance_status = models.CharField(
        max_length=10,
        choices=AttendanceStatus.CHOICES,
        default=AttendanceStatus.PRESENT,
    )

    class Meta:
        db_table = 'results_subject_detail'
        ordering = ['subject__name']

    def __str__(self):
        return f"{self.student_result.student.full_name} — {self.subject.name}: {self.grade}"
