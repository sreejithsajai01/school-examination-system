from django.contrib import admin
from .models import Subject, ClassSubject


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['subject_code', 'name', 'created_at']
    search_fields = ['name', 'subject_code']


@admin.register(ClassSubject)
class ClassSubjectAdmin(admin.ModelAdmin):
    list_display = ['academic_class', 'subject']
    list_filter = ['academic_class']
    search_fields = ['subject__name', 'academic_class__name']
