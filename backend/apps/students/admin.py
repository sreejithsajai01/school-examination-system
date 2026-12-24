from django.contrib import admin
from .models import Student, StudentEnrollment


class EnrollmentInline(admin.TabularInline):
    model = StudentEnrollment
    extra = 0
    readonly_fields = ['created_at']


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['admission_number', 'full_name', 'gender', 'status', 'created_at']
    list_filter = ['status', 'gender']
    search_fields = ['admission_number', 'first_name', 'last_name']
    inlines = [EnrollmentInline]


@admin.register(StudentEnrollment)
class StudentEnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'academic_year', 'academic_class', 'section', 'enrollment_status']
    list_filter = ['enrollment_status', 'academic_year', 'academic_class']
    search_fields = ['student__first_name', 'student__last_name', 'student__admission_number']
