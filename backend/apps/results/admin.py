from django.contrib import admin
from .models import ResultPublication, StudentResult, ResultSubjectDetail


class StudentResultInline(admin.TabularInline):
    model = StudentResult
    extra = 0
    readonly_fields = ['created_at']
    show_change_link = True


@admin.register(ResultPublication)
class ResultPublicationAdmin(admin.ModelAdmin):
    list_display = ['examination', 'version_number', 'publication_status', 'published_by', 'published_at']
    list_filter = ['publication_status']
    inlines = [StudentResultInline]


class SubjectDetailInline(admin.TabularInline):
    model = ResultSubjectDetail
    extra = 0


@admin.register(StudentResult)
class StudentResultAdmin(admin.ModelAdmin):
    list_display = ['student', 'result_publication', 'percentage', 'overall_grade', 'result_status']
    list_filter = ['result_status']
    inlines = [SubjectDetailInline]


@admin.register(ResultSubjectDetail)
class ResultSubjectDetailAdmin(admin.ModelAdmin):
    list_display = ['student_result', 'subject', 'obtained_marks', 'maximum_marks', 'grade']
