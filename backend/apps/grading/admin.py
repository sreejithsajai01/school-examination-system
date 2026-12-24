from django.contrib import admin
from .models import GradingScheme, GradingVersion, GradeRange


class GradeRangeInline(admin.TabularInline):
    model = GradeRange
    extra = 1


class GradingVersionInline(admin.TabularInline):
    model = GradingVersion
    extra = 0


@admin.register(GradingScheme)
class GradingSchemeAdmin(admin.ModelAdmin):
    list_display = ['name', 'academic_year', 'created_at']
    inlines = [GradingVersionInline]


@admin.register(GradingVersion)
class GradingVersionAdmin(admin.ModelAdmin):
    list_display = ['grading_scheme', 'version_number', 'status', 'created_at']
    list_filter = ['status']
    inlines = [GradeRangeInline]


@admin.register(GradeRange)
class GradeRangeAdmin(admin.ModelAdmin):
    list_display = ['grading_version', 'grade', 'minimum_percentage', 'maximum_percentage']
    list_filter = ['grading_version']
