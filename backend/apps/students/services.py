"""Business logic for student enrollment management."""
from django.db import transaction
from django.utils import timezone
from common.constants import EnrollmentStatus, StudentStatus
from common.exceptions import ServiceError
from .models import Student, StudentEnrollment


class EnrollmentService:

    @staticmethod
    @transaction.atomic
    def enroll_student(student, academic_year, academic_class, section, start_date, enrolled_by=None):
        """Create a new enrollment for a student."""
        # Check for existing active enrollment in the same year
        existing = StudentEnrollment.objects.filter(
            student=student,
            academic_year=academic_year,
            enrollment_status=EnrollmentStatus.ACTIVE,
        ).first()
        if existing:
            raise ServiceError(
                f'Student already has an active enrollment in {academic_year.name}.'
            )

        enrollment = StudentEnrollment.objects.create(
            student=student,
            academic_year=academic_year,
            academic_class=academic_class,
            section=section,
            start_date=start_date,
            enrollment_status=EnrollmentStatus.ACTIVE,
        )

        # Log to audit if user provided
        if enrolled_by:
            try:
                from apps.audit.services import AuditService
                AuditService.log(
                    user=enrolled_by,
                    action='ENROLL',
                    entity_type='StudentEnrollment',
                    entity_id=str(enrollment.id),
                    new_data={
                        'student': str(student.id),
                        'academic_year': str(academic_year.id),
                        'academic_class': str(academic_class.id),
                        'section': str(section.id),
                    },
                )
            except Exception:
                pass

        return enrollment

    @staticmethod
    @transaction.atomic
    def transfer_student(student, new_class, new_section, academic_year,
                         transfer_date, transferred_by=None):
        """Transfer a student to a new class/section.

        1. Close the current active enrollment.
        2. Create a new active enrollment in the new class/section.
        3. Log the transfer.
        """
        # Find current active enrollment
        current_enrollment = StudentEnrollment.objects.filter(
            student=student,
            academic_year=academic_year,
            enrollment_status=EnrollmentStatus.ACTIVE,
        ).first()

        if not current_enrollment:
            raise ServiceError(
                f'No active enrollment found for {student.full_name} in {academic_year.name}.'
            )

        # Validate new section belongs to new class
        if new_section.academic_class_id != new_class.id:
            raise ServiceError('Section does not belong to the selected class.')

        old_data = {
            'academic_class': str(current_enrollment.academic_class_id),
            'section': str(current_enrollment.section_id),
        }

        # Close current enrollment
        current_enrollment.end_date = transfer_date
        current_enrollment.enrollment_status = EnrollmentStatus.TRANSFERRED
        current_enrollment.save(update_fields=['end_date', 'enrollment_status'])

        # Create new enrollment
        new_enrollment = StudentEnrollment.objects.create(
            student=student,
            academic_year=academic_year,
            academic_class=new_class,
            section=new_section,
            start_date=transfer_date,
            enrollment_status=EnrollmentStatus.ACTIVE,
        )

        # Log
        if transferred_by:
            try:
                from apps.audit.services import AuditService
                AuditService.log(
                    user=transferred_by,
                    action='TRANSFER',
                    entity_type='Student',
                    entity_id=str(student.id),
                    old_data=old_data,
                    new_data={
                        'academic_class': str(new_class.id),
                        'section': str(new_section.id),
                        'transfer_date': str(transfer_date),
                    },
                )
            except Exception:
                pass

        return new_enrollment
