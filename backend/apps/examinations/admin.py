from django.contrib import admin
from .models import Examination, ExaminationSubject


class ExaminationSubjectInline(admin.TabularInline):
    model = ExaminationSubject
    extra = 1


@admin.register(Examination)
class ExaminationAdmin(admin.ModelAdmin):
    list_display = ['name', 'academic_year', 'academic_class', 'examination_type', 'status']
    list_filter = ['status', 'examination_type', 'academic_year']
    search_fields = ['name']
    inlines = [ExaminationSubjectInline]


@admin.register(ExaminationSubject)
class ExaminationSubjectAdmin(admin.ModelAdmin):
    list_display = ['examination', 'subject', 'maximum_marks', 'passing_marks']
    list_filter = ['examination']
    search_fields = ['examination__name', 'subject__name']
