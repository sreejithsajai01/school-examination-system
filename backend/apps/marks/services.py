"""Business logic for marks management."""
from decimal import Decimal
from django.db import transaction
from common.constants import AdjustmentType, AttendanceStatus
from common.exceptions import ServiceError
from .models import Mark, MarkAdjustment, MarkHistory
from .validators import validate_marks_within_range, validate_grace_marks


class MarksService:

    @staticmethod
    @transaction.atomic
    def bulk_enter_marks(data_list: list, entered_by) -> list:
        """Create or update marks in bulk.

        Each item in data_list should be a dict with:
            examination_subject_id, student_id, original_marks, attendance_status
        """
        results = []
        for item in data_list:
            exam_subject_id = item['examination_subject']
            student_id = item['student']
            marks = item.get('original_marks')
            attendance = item.get('attendance_status', AttendanceStatus.PRESENT)
            attempt = item.get('attempt_number', 1)

            # Validate marks against maximum
            from apps.examinations.models import ExaminationSubject
            try:
                exam_subject = ExaminationSubject.objects.get(id=exam_subject_id)
            except ExaminationSubject.DoesNotExist:
                raise ServiceError(f'ExaminationSubject {exam_subject_id} not found.')

            if marks is not None:
                validate_marks_within_range(marks, exam_subject.maximum_marks)

            mark, created = Mark.objects.get_or_create(
                examination_subject_id=exam_subject_id,
                student_id=student_id,
                attempt_number=attempt,
                defaults={
                    'original_marks': marks,
                    'attendance_status': attendance,
                },
            )

            if not created:
                # Record history before updating
                MarkHistory.objects.create(
                    mark=mark,
                    previous_marks=mark.original_marks,
                    updated_marks=marks,
                    previous_attendance=mark.attendance_status,
                    updated_attendance=attendance,
                    reason='Bulk update',
                    changed_by=entered_by,
                )
                mark.original_marks = marks
                mark.attendance_status = attendance
                mark.save(update_fields=['original_marks', 'attendance_status', 'updated_at'])

            results.append(mark)

        return results

    @staticmethod
    @transaction.atomic
    def apply_grace(mark_id, grace_marks, reason: str, approved_by) -> Mark:
        """Apply grace marks to an existing mark."""
        try:
            mark = Mark.objects.select_for_update().get(id=mark_id)
        except Mark.DoesNotExist:
            raise ServiceError(f'Mark {mark_id} not found.')

        grace_marks = Decimal(str(grace_marks))
        validate_grace_marks(
            original_marks=mark.original_marks,
            grace_marks=grace_marks,
            maximum_marks=mark.examination_subject.maximum_marks,
        )

        MarkAdjustment.objects.create(
            mark=mark,
            adjustment_type=AdjustmentType.GRACE,
            adjustment_marks=grace_marks,
            reason=reason,
            approved_by=approved_by,
        )
        return mark

    @staticmethod
    @transaction.atomic
    def correct_mark(mark_id, new_marks, reason: str, corrected_by) -> Mark:
        """Correct a mark after publication (creates CORRECTION adjustment)."""
        try:
            mark = Mark.objects.select_for_update().get(id=mark_id)
        except Mark.DoesNotExist:
            raise ServiceError(f'Mark {mark_id} not found.')

        new_marks = Decimal(str(new_marks))
        validate_marks_within_range(new_marks, mark.examination_subject.maximum_marks)

        # Record history
        MarkHistory.objects.create(
            mark=mark,
            previous_marks=mark.original_marks,
            updated_marks=new_marks,
            previous_attendance=mark.attendance_status,
            updated_attendance=mark.attendance_status,
            reason=reason,
            changed_by=corrected_by,
        )

        # Create correction adjustment (difference)
        diff = new_marks - (mark.original_marks or Decimal('0'))
        MarkAdjustment.objects.create(
            mark=mark,
            adjustment_type=AdjustmentType.CORRECTION,
            adjustment_marks=diff,
            reason=reason,
            approved_by=corrected_by,
        )

        mark.original_marks = new_marks
        mark.save(update_fields=['original_marks', 'updated_at'])
        return mark
