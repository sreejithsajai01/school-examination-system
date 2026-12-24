from django.contrib import admin
from .models import Mark, MarkAdjustment, MarkHistory


class MarkAdjustmentInline(admin.TabularInline):
    model = MarkAdjustment
    extra = 0
    readonly_fields = ['created_at']


@admin.register(Mark)
class MarkAdmin(admin.ModelAdmin):
    list_display = ['student', 'examination_subject', 'original_marks', 'attendance_status', 'attempt_number']
    list_filter = ['attendance_status', 'attempt_number', 'examination_subject__examination']
    search_fields = ['student__first_name', 'student__last_name', 'student__admission_number']
    inlines = [MarkAdjustmentInline]


@admin.register(MarkAdjustment)
class MarkAdjustmentAdmin(admin.ModelAdmin):
    list_display = ['mark', 'adjustment_type', 'adjustment_marks', 'approved_by', 'created_at']
    list_filter = ['adjustment_type']


@admin.register(MarkHistory)
class MarkHistoryAdmin(admin.ModelAdmin):
    list_display = ['mark', 'previous_marks', 'updated_marks', 'changed_by', 'created_at']
    readonly_fields = ['created_at']
