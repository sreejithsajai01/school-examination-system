"""Subject and ClassSubject models."""
import uuid
from django.db import models
from apps.academics.models import Class


class Subject(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    subject_code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'subjects_subject'
        ordering = ['name']

    def __str__(self):
        return f"{self.subject_code} - {self.name}"


class ClassSubject(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    academic_class = models.ForeignKey(
        Class, on_delete=models.CASCADE, related_name='class_subjects'
    )
    subject = models.ForeignKey(
        Subject, on_delete=models.CASCADE, related_name='class_subjects'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'subjects_class_subject'
        unique_together = [('academic_class', 'subject')]
        ordering = ['academic_class__name', 'subject__name']

    def __str__(self):
        return f"{self.academic_class.name} - {self.subject.name}"
