from django.contrib import admin
from .models import SupplementaryExam, SupplementaryAttempt


@admin.register(SupplementaryExam)
class SupplementaryExamAdmin(admin.ModelAdmin):
    list_display = ['original_examination', 'supplementary_examination', 'created_at']


@admin.register(SupplementaryAttempt)
class SupplementaryAttemptAdmin(admin.ModelAdmin):
    list_display = ['student', 'examination_subject', 'attempt_number', 'attempt_status']
    list_filter = ['attempt_status']
