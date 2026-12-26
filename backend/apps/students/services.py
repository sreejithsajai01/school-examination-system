"""Business logic for student enrollment management."""
from django.db import transaction
from django.db.models import Q
from common.constants import EnrollmentStatus
from common.exceptions import ServiceError
from apps.academics.models import AcademicYear, Class, Section
from apps.audit.models import AuditLog
from apps.audit.services import AuditService
from .models import StudentEnrollment


class EnrollmentService:

    @staticmethod
    @transaction.atomic
    def enroll_student(student, academic_year, academic_class, section, start_date,
                       enrolled_by=None, request=None):
        """Create a new enrollment for a student."""
        if section.academic_class_id != academic_class.id:
            raise ServiceError('Section does not belong to the selected class.')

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
            AuditService.log_safe(
                user=enrolled_by,
                action='ENROLL',
                entity_type='Student',
                entity_id=str(student.id),
                new_data={
                    'student': str(student.id),
                    'student_name': student.full_name,
                    'admission_number': student.admission_number,
                    'enrollment_id': str(enrollment.id),
                    'academic_year': str(academic_year.id),
                    'academic_year_name': academic_year.name,
                    'academic_class': str(academic_class.id),
                    'class_name': academic_class.name,
                    'section': str(section.id),
                    'section_name': section.name,
                    'start_date': start_date.isoformat(),
                    'enrollment_status': EnrollmentStatus.ACTIVE,
                },
                reason=(
                    f"Enrolled in {academic_class.name} / {section.name} "
                    f"({academic_year.name})"
                ),
                request=request,
            )

        return enrollment

    @staticmethod
    @transaction.atomic
    def transfer_student(student, new_class, new_section, academic_year,
                         transfer_date, transferred_by=None, request=None):
        """Transfer a student to a new class/section.

        1. Close the current active enrollment.
        2. Create a new active enrollment in the new class/section.
        3. Log the transfer (marks and historical enrollments are never modified).
        """
        # Find current active enrollment
        current_enrollment = StudentEnrollment.objects.select_related(
            'academic_year', 'academic_class', 'section'
        ).filter(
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
            'student': str(student.id),
            'student_name': student.full_name,
            'admission_number': student.admission_number,
            'enrollment_id': str(current_enrollment.id),
            'academic_year': str(academic_year.id),
            'academic_year_name': academic_year.name,
            'academic_class': str(current_enrollment.academic_class_id),
            'class_name': current_enrollment.academic_class.name,
            'section': str(current_enrollment.section_id),
            'section_name': current_enrollment.section.name,
            'start_date': current_enrollment.start_date.isoformat(),
            'enrollment_status': current_enrollment.enrollment_status,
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
            AuditService.log_safe(
                user=transferred_by,
                action='TRANSFER',
                entity_type='Student',
                entity_id=str(student.id),
                old_data=old_data,
                new_data={
                    'student': str(student.id),
                    'student_name': student.full_name,
                    'admission_number': student.admission_number,
                    'enrollment_id': str(new_enrollment.id),
                    'academic_year': str(academic_year.id),
                    'academic_year_name': academic_year.name,
                    'academic_class': str(new_class.id),
                    'class_name': new_class.name,
                    'section': str(new_section.id),
                    'section_name': new_section.name,
                    'start_date': transfer_date.isoformat(),
                    'transfer_date': transfer_date.isoformat(),
                    'enrollment_status': EnrollmentStatus.ACTIVE,
                },
                reason=(
                    f"Transferred from {current_enrollment.academic_class.name} / "
                    f"{current_enrollment.section.name} to {new_class.name} / "
                    f"{new_section.name} ({academic_year.name})"
                ),
                request=request,
            )

        return new_enrollment

    @staticmethod
    def get_section_history(student):
        """Return enrollment/transfer events for a student with readable labels."""
        enrollment_ids = [
            str(eid) for eid in StudentEnrollment.objects.filter(
                student=student
            ).values_list('id', flat=True)
        ]
        query = Q(entity_type='Student', entity_id=str(student.id))
        if enrollment_ids:
            query |= Q(entity_type='StudentEnrollment', entity_id__in=enrollment_ids)
        logs = (
            AuditLog.objects.filter(
                query, action__in=['ENROLL', 'TRANSFER']
            )
            .select_related('user')
            .order_by('-created_at')
        )

        class_names = {str(c.id): c.name for c in Class.objects.only('id', 'name')}
        section_names = {str(s.id): s.name for s in Section.objects.only('id', 'name')}
        year_names = {str(y.id): y.name for y in AcademicYear.objects.only('id', 'name')}

        def resolve(data, pk_key, name_keys, names_map):
            if not data:
                return None
            for name_key in name_keys:
                if data.get(name_key):
                    return data[name_key]
            raw = data.get(pk_key)
            if raw is None:
                return None
            return names_map.get(str(raw), str(raw))

        history = []
        for log in logs:
            old = log.old_data if isinstance(log.old_data, dict) else {}
            new = log.new_data if isinstance(log.new_data, dict) else {}

            old_year = resolve(
                old, 'academic_year', ('academic_year_name', 'year_name'), year_names
            )
            old_class = resolve(
                old, 'academic_class', ('class_name', 'academic_class_name'), class_names
            )
            old_section = resolve(old, 'section', ('section_name',), section_names)
            to_year = resolve(
                new, 'academic_year', ('academic_year_name', 'year_name'), year_names
            )
            to_class = resolve(
                new, 'academic_class', ('class_name', 'academic_class_name'), class_names
            )
            to_section = resolve(new, 'section', ('section_name',), section_names)

            effective_date = (
                new.get('transfer_date')
                or new.get('start_date')
                or log.created_at.date().isoformat()
            )
            reason = log.reason or ''
            if not reason:
                if old_class or old_section:
                    reason = (
                        f"Transferred from {old_class or '—'} / {old_section or '—'} "
                        f"to {to_class or '—'} / {to_section or '—'}"
                    )
                elif to_class or to_section:
                    reason = f"Enrolled in {to_class or '—'} / {to_section or '—'}"

            history.append({
                'id': str(log.id),
                'action': log.action,
                'changed_at': log.created_at.isoformat(),
                'changed_by': log.user.username if log.user else 'system',
                'effective_date': effective_date,
                'from_academic_year': old_year,
                'from_class': old_class,
                'from_section': old_section,
                'to_academic_year': to_year,
                'to_class': to_class,
                'to_section': to_section,
                'reason': reason,
            })

        return history
