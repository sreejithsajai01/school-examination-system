"""Business logic for marks management."""
from decimal import Decimal
from django.db import transaction
from apps.audit.services import AuditService
from common.constants import AdjustmentType, AttendanceStatus
from common.exceptions import ServiceError
from .models import Mark, MarkAdjustment, MarkHistory
from .validators import validate_marks_within_range, validate_grace_marks


def _flag_publications_for_recalculation(mark: Mark) -> None:
    """Mark any active published result for recalculation after a mark change."""
    from apps.results.models import ResultPublication
    from common.constants import PublicationStatus

    ResultPublication.objects.filter(
        examination=mark.examination_subject.examination,
        publication_status=PublicationStatus.PUBLISHED,
    ).update(publication_status=PublicationStatus.REQUIRES_RECALCULATION)


class MarksService:

    @staticmethod
    @transaction.atomic
    def bulk_enter_marks(data_list: list, entered_by) -> list:
        """Create or update marks in bulk.

        Each item in data_list should be a dict with:
            examination_subject_id, student_id, original_marks, attendance_status
        """
        results = []
        audit_entries = []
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

            old_data = None
            if not created:
                old_data = {
                    'original_marks': mark.original_marks,
                    'attendance_status': mark.attendance_status,
                }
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

            audit_entries.append({
                'user': entered_by,
                'action': 'MARK_UPDATE',
                'entity_type': 'Mark',
                'entity_id': str(mark.id),
                'old_data': old_data,
                'new_data': {
                    'examination_subject': str(mark.examination_subject_id),
                    'student': str(mark.student_id),
                    'original_marks': mark.original_marks,
                    'attendance_status': mark.attendance_status,
                    'attempt_number': mark.attempt_number,
                },
                'reason': 'Bulk mark entry',
            })
            results.append(mark)

        AuditService.log_many_safe(audit_entries)
        return results

    @staticmethod
    @transaction.atomic
    def apply_grace(mark_id, grace_marks, reason: str, approved_by) -> Mark:
        """Apply grace marks to an existing mark."""
        try:
            mark = Mark.objects.select_for_update().get(id=mark_id)
        except Mark.DoesNotExist:
            raise ServiceError(f'Mark {mark_id} not found.')

        if mark.attendance_status != AttendanceStatus.PRESENT:
            raise ServiceError('Grace marks can only be applied to PRESENT marks.')

        grace_marks = Decimal(str(grace_marks))
        existing_adjustments = sum(
            (adj.adjustment_marks for adj in mark.adjustments.all()),
            Decimal('0'),
        )
        validate_grace_marks(
            original_marks=(mark.original_marks or Decimal('0')) + existing_adjustments,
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
        _flag_publications_for_recalculation(mark)
        AuditService.log_safe(
            user=approved_by,
            action='GRACE',
            entity_type='Mark',
            entity_id=str(mark.id),
            old_data={
                'original_marks': mark.original_marks,
                'existing_adjustment_total': existing_adjustments,
            },
            new_data={
                'grace_marks': grace_marks,
                'new_adjustment_total': existing_adjustments + grace_marks,
                'reason': reason,
                'approved_by': str(approved_by.id) if approved_by else None,
            },
            reason=reason,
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

        existing_adjustments = sum(
            (adj.adjustment_marks for adj in mark.adjustments.all()),
            Decimal('0'),
        )
        current_marks = (mark.original_marks or Decimal('0')) + existing_adjustments

        # Record history; the original mark stays intact and the correction
        # is stored as a CORRECTION adjustment (difference from current marks).
        MarkHistory.objects.create(
            mark=mark,
            previous_marks=current_marks,
            updated_marks=new_marks,
            previous_attendance=mark.attendance_status,
            updated_attendance=mark.attendance_status,
            reason=reason,
            changed_by=corrected_by,
        )

        diff = new_marks - current_marks
        MarkAdjustment.objects.create(
            mark=mark,
            adjustment_type=AdjustmentType.CORRECTION,
            adjustment_marks=diff,
            reason=reason,
            approved_by=corrected_by,
        )
        _flag_publications_for_recalculation(mark)
        AuditService.log_safe(
            user=corrected_by,
            action='CORRECTION',
            entity_type='Mark',
            entity_id=str(mark.id),
            old_data={
                'marks': current_marks,
                'original_marks': mark.original_marks,
                'existing_adjustment_total': existing_adjustments,
            },
            new_data={
                'marks': new_marks,
                'correction_adjustment': diff,
                'new_adjustment_total': existing_adjustments + diff,
                'reason': reason,
                'corrected_by': str(corrected_by.id) if corrected_by else None,
            },
            reason=reason,
        )
        return mark
