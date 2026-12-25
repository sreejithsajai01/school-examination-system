"""Result publication service."""
from decimal import Decimal
from django.db import transaction
from django.utils import timezone
from common.constants import PublicationStatus
from common.exceptions import ServiceError
from apps.audit.services import AuditService
from .models import ResultPublication, StudentResult, ResultSubjectDetail
from .calculators import ResultCalculator, StudentCalculationResult
from apps.examinations.models import Examination
from apps.grading.models import GradingVersion
from apps.subjects.models import Subject


class ResultPublicationService:

    @staticmethod
    def calculate_preview(examination_id: str, grading_version_id: str) -> list:
        """Calculate results without persisting — returns a list of dicts."""
        try:
            examination = Examination.objects.get(id=examination_id)
        except Examination.DoesNotExist:
            raise ServiceError(f'Examination {examination_id} not found.')
        try:
            grading_version = GradingVersion.objects.get(id=grading_version_id)
        except GradingVersion.DoesNotExist:
            raise ServiceError(f'GradingVersion {grading_version_id} not found.')

        calculator = ResultCalculator(grading_version)
        raw_results = calculator.calculate_all_results(examination)
        return [_result_to_dict(r) for r in raw_results]

    @staticmethod
    @transaction.atomic
    def publish(examination_id: str, grading_version_id: str, published_by) -> ResultPublication:
        """Calculate and publish results, creating all DB records atomically."""
        try:
            examination = (
                Examination.objects
                .select_for_update()
                .get(id=examination_id)
            )
        except Examination.DoesNotExist:
            raise ServiceError(f'Examination {examination_id} not found.')
        try:
            grading_version = GradingVersion.objects.get(id=grading_version_id)
        except GradingVersion.DoesNotExist:
            raise ServiceError(f'GradingVersion {grading_version_id} not found.')

        # Check for an already-published or awaiting-recalculation publication
        existing = ResultPublication.objects.filter(
            examination=examination,
            publication_status__in=[
                PublicationStatus.PUBLISHED,
                PublicationStatus.REQUIRES_RECALCULATION,
            ],
        ).first()
        if existing:
            raise ServiceError(
                f'An active publication already exists (v{existing.version_number}). '
                'Use recalculate_and_publish to create a new version.'
            )

        # Determine version number
        last = ResultPublication.objects.filter(
            examination=examination
        ).order_by('-version_number').first()
        version_number = (last.version_number + 1) if last else 1

        calculator = ResultCalculator(grading_version)
        raw_results = calculator.calculate_all_results(examination)

        publication = ResultPublication.objects.create(
            examination=examination,
            grading_version=grading_version,
            version_number=version_number,
            publication_status=PublicationStatus.PUBLISHED,
            published_by=published_by,
            published_at=timezone.now(),
        )

        _persist_results(publication, raw_results)
        AuditService.log_safe(
            user=published_by,
            action='PUBLISH',
            entity_type='ResultPublication',
            entity_id=str(publication.id),
            new_data={
                'examination': str(examination.id),
                'examination_name': examination.name,
                'grading_version': str(grading_version.id),
                'version_number': publication.version_number,
                'publication_status': publication.publication_status,
                'student_count': len(raw_results),
            },
        )
        return publication

    @staticmethod
    @transaction.atomic
    def recalculate_and_publish(
        publication_id: str,
        grading_version_id: str,
        published_by,
    ) -> ResultPublication:
        """Supersede an existing publication and create a recalculated version."""
        try:
            old_publication = ResultPublication.objects.select_for_update().get(
                id=publication_id
            )
        except ResultPublication.DoesNotExist:
            raise ServiceError(f'Publication {publication_id} not found.')

        try:
            grading_version = GradingVersion.objects.get(id=grading_version_id)
        except GradingVersion.DoesNotExist:
            raise ServiceError(f'GradingVersion {grading_version_id} not found.')
        examination = old_publication.examination
        old_version_number = old_publication.version_number
        old_status = old_publication.publication_status

        # Use the next free version number, even if the selected publication is
        # older than the latest one (for example an old REQUIRES_RECALCULATION row).
        publications = list(
            ResultPublication.objects
            .select_for_update()
            .filter(examination=examination)
            .order_by('-version_number')
        )
        new_version = (publications[0].version_number if publications else 0) + 1

        # All previously active versions are superseded by the new publication.
        for publication in publications:
            should_supersede = (
                publication.id == old_publication.id
                or publication.publication_status in (
                    PublicationStatus.PUBLISHED,
                    PublicationStatus.REQUIRES_RECALCULATION,
                )
            )
            if should_supersede and publication.publication_status != PublicationStatus.SUPERSEDED:
                publication.publication_status = PublicationStatus.SUPERSEDED
                publication.save(update_fields=['publication_status'])

        calculator = ResultCalculator(grading_version)
        raw_results = calculator.calculate_all_results(examination)

        new_publication = ResultPublication.objects.create(
            examination=examination,
            grading_version=grading_version,
            version_number=new_version,
            publication_status=PublicationStatus.PUBLISHED,
            published_by=published_by,
            published_at=timezone.now(),
            supersedes_publication=old_publication,
        )

        _persist_results(new_publication, raw_results)
        AuditService.log_safe(
            user=published_by,
            action='RECALCULATE',
            entity_type='ResultPublication',
            entity_id=str(new_publication.id),
            old_data={
                'publication': str(old_publication.id),
                'version_number': old_version_number,
                'publication_status': old_status,
            },
            new_data={
                'examination': str(examination.id),
                'examination_name': examination.name,
                'grading_version': str(grading_version.id),
                'version_number': new_publication.version_number,
                'publication_status': new_publication.publication_status,
                'student_count': len(raw_results),
                'supersedes_publication': str(old_publication.id),
            },
        )
        return new_publication


def _persist_results(publication: ResultPublication, raw_results: list):
    """Write StudentResult and ResultSubjectDetail rows for a publication."""
    from apps.students.models import Student

    subject_cache = {str(s.id): s for s in Subject.objects.all()}
    student_ids = [r.student_id for r in raw_results]
    student_cache = {
        str(s.id): s
        for s in Student.objects.filter(id__in=student_ids)
    }

    student_results = []
    subject_details = []

    for calc_result in raw_results:
        student = student_cache.get(str(calc_result.student_id))
        if not student:
            continue

        student_result = StudentResult(
            result_publication=publication,
            student=student,
            total_marks=calc_result.total_obtained,
            maximum_marks=calc_result.total_maximum,
            percentage=calc_result.percentage,
            overall_grade=calc_result.overall_grade,
            result_status=calc_result.result_status,
        )
        student_results.append(student_result)

        for sr in calc_result.subject_results:
            subject = subject_cache.get(sr.subject_id)
            if not subject:
                continue
            subject_details.append(ResultSubjectDetail(
                student_result=student_result,
                subject=subject,
                examination_subject_id=sr.examination_subject_id,
                original_marks=sr.original_marks,
                adjustment_marks=sr.adjustment_marks,
                obtained_marks=sr.obtained_marks,
                maximum_marks=sr.maximum_marks,
                percentage=sr.percentage,
                grade=sr.grade,
                attendance_status=sr.attendance_status,
            ))

    if student_results:
        StudentResult.objects.bulk_create(student_results)
    if subject_details:
        ResultSubjectDetail.objects.bulk_create(subject_details)


def _result_to_dict(r: StudentCalculationResult) -> dict:
    return {
        'student_id': r.student_id,
        'student_name': r.student_name,
        'admission_number': r.admission_number,
        'total_obtained': str(r.total_obtained),
        'total_maximum': str(r.total_maximum),
        'percentage': str(r.percentage),
        'overall_grade': r.overall_grade,
        'result_status': r.result_status,
        'subjects': [
            {
                'subject_id': s.subject_id,
                'subject_name': s.subject_name,
                'original_marks': str(s.original_marks) if s.original_marks is not None else None,
                'adjustment_marks': str(s.adjustment_marks),
                'obtained_marks': str(s.obtained_marks) if s.obtained_marks is not None else None,
                'maximum_marks': str(s.maximum_marks),
                'percentage': str(s.percentage) if s.percentage is not None else None,
                'grade': s.grade,
                'attendance_status': s.attendance_status,
            }
            for s in r.subject_results
        ],
    }
