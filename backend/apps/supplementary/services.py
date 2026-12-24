"""Supplementary exam business logic."""
from django.db import transaction
from common.exceptions import ServiceError
from .models import SupplementaryExam, SupplementaryAttempt
from common.constants import SupplementaryAttemptStatus


class SupplementaryService:

    @staticmethod
    @transaction.atomic
    def create_attempt(student, examination_subject, attempt_number=2):
        """Create a supplementary attempt for a failed student."""
        existing = SupplementaryAttempt.objects.filter(
            student=student,
            examination_subject=examination_subject,
            attempt_number=attempt_number,
        ).first()
        if existing:
            raise ServiceError(
                f'Attempt {attempt_number} already exists for this student and subject.'
            )
        return SupplementaryAttempt.objects.create(
            student=student,
            examination_subject=examination_subject,
            attempt_number=attempt_number,
            attempt_status=SupplementaryAttemptStatus.PENDING,
        )
