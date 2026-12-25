"""Result calculation logic using Decimal arithmetic throughout."""
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from typing import Optional, List

from apps.marks.models import Mark
from apps.examinations.models import ExaminationSubject
from apps.grading.models import GradingVersion, GradeRange
from apps.grading.services import GradingService
from common.constants import AttendanceStatus, ResultStatus


def _d(value) -> Decimal:
    """Safely convert a value to Decimal."""
    if value is None:
        return Decimal('0')
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError):
        return Decimal('0')


def _round2(value: Decimal) -> Decimal:
    return value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


@dataclass
class SubjectResult:
    subject_id: str
    subject_name: str
    examination_subject_id: Optional[str]
    original_marks: Optional[Decimal]
    adjustment_marks: Decimal
    obtained_marks: Optional[Decimal]
    maximum_marks: Decimal
    passing_marks: Decimal
    percentage: Optional[Decimal]
    grade: str
    attendance_status: str
    passed: bool


@dataclass
class StudentCalculationResult:
    student_id: str
    student_name: str = ''
    admission_number: str = ''
    subject_results: List[SubjectResult] = field(default_factory=list)
    total_obtained: Decimal = Decimal('0')
    total_maximum: Decimal = Decimal('0')
    percentage: Decimal = Decimal('0')
    overall_grade: str = 'N/A'
    result_status: str = ResultStatus.INCOMPLETE


class ResultCalculator:

    def __init__(self, grading_version: GradingVersion):
        self.grading_version = grading_version
        self.grading_service = GradingService()
        self._grade_ranges = None

    def _get_grade_ranges(self):
        if self._grade_ranges is None:
            self._grade_ranges = list(
                GradeRange.objects.filter(
                    grading_version=self.grading_version
                ).order_by('-minimum_percentage')
            )
        return self._grade_ranges

    def calculate_subject(
        self,
        mark: Optional[Mark],
        mark_adjustments: list,
        exam_subject: ExaminationSubject,
    ) -> SubjectResult:
        """Calculate result for a single subject entry."""
        maximum = _d(exam_subject.maximum_marks)
        passing = _d(exam_subject.passing_marks)

        if mark is None:
            # No mark entered — treat as absent
            return SubjectResult(
                subject_id=str(exam_subject.subject_id),
                subject_name=exam_subject.subject.name,
                examination_subject_id=str(exam_subject.id),
                original_marks=None,
                adjustment_marks=Decimal('0'),
                obtained_marks=None,
                maximum_marks=maximum,
                passing_marks=passing,
                percentage=None,
                grade='AB',
                attendance_status=AttendanceStatus.ABSENT,
                passed=False,
            )

        attendance = mark.attendance_status

        if attendance == AttendanceStatus.ABSENT:
            return SubjectResult(
                subject_id=str(exam_subject.subject_id),
                subject_name=exam_subject.subject.name,
                examination_subject_id=str(exam_subject.id),
                original_marks=None,
                adjustment_marks=Decimal('0'),
                obtained_marks=None,
                maximum_marks=maximum,
                passing_marks=passing,
                percentage=None,
                grade='AB',
                attendance_status=AttendanceStatus.ABSENT,
                passed=False,
            )

        if attendance == AttendanceStatus.EXEMPTED:
            # Excluded from totals
            return SubjectResult(
                subject_id=str(exam_subject.subject_id),
                subject_name=exam_subject.subject.name,
                examination_subject_id=str(exam_subject.id),
                original_marks=_d(mark.original_marks),
                adjustment_marks=Decimal('0'),
                obtained_marks=None,
                maximum_marks=maximum,
                passing_marks=passing,
                percentage=None,
                grade='EX',
                attendance_status=AttendanceStatus.EXEMPTED,
                passed=True,  # Exempted does not count as fail
            )

        # PRESENT — apply adjustments
        original = _d(mark.original_marks)
        total_adjustment = Decimal('0')
        for adj in mark_adjustments:
            total_adjustment += _d(adj.adjustment_marks)

        obtained = original + total_adjustment
        # Cap at maximum
        obtained = min(obtained, maximum)
        obtained = max(obtained, Decimal('0'))

        if maximum > 0:
            pct = _round2((obtained / maximum) * Decimal('100'))
        else:
            pct = Decimal('0')

        grade = self.grading_service.get_grade_for_percentage(
            self.grading_version, pct, ranges=self._get_grade_ranges()
        )
        passed = obtained >= passing

        return SubjectResult(
            subject_id=str(exam_subject.subject_id),
            subject_name=exam_subject.subject.name,
            examination_subject_id=str(exam_subject.id),
            original_marks=original,
            adjustment_marks=total_adjustment,
            obtained_marks=obtained,
            maximum_marks=maximum,
            passing_marks=passing,
            percentage=pct,
            grade=grade,
            attendance_status=AttendanceStatus.PRESENT,
            passed=passed,
        )

    def calculate_student_result(
        self,
        student,
        examination,
        exam_subjects=None,
        marks_by_subject=None,
    ) -> StudentCalculationResult:
        """Calculate overall result for one student in one examination."""
        if exam_subjects is None:
            exam_subjects = list(
                ExaminationSubject.objects.filter(examination=examination)
                .select_related('subject')
            )
        if marks_by_subject is None:
            marks = (
                Mark.objects
                .filter(
                    examination_subject__in=exam_subjects,
                    student=student,
                    attempt_number=1,
                )
                .prefetch_related('adjustments')
            )
            marks_by_subject = {
                str(mark.examination_subject_id): mark for mark in marks
            }

        result = StudentCalculationResult(
            student_id=str(student.id),
            student_name=student.full_name,
            admission_number=student.admission_number,
        )

        all_absent = True
        any_fail = False

        for exam_subject in exam_subjects:
            mark = marks_by_subject.get(str(exam_subject.id))
            adjustments = list(mark.adjustments.all()) if mark else []
            subject_result = self.calculate_subject(mark, adjustments, exam_subject)
            result.subject_results.append(subject_result)

            # Accumulate totals (skip EXEMPTED and ABSENT in totals)
            if subject_result.attendance_status == AttendanceStatus.PRESENT:
                result.total_obtained += subject_result.obtained_marks or Decimal('0')
                result.total_maximum += subject_result.maximum_marks
                all_absent = False
                if not subject_result.passed:
                    any_fail = True
            elif subject_result.attendance_status == AttendanceStatus.ABSENT:
                any_fail = True
                # Still count in maximum for overall percentage
                result.total_maximum += subject_result.maximum_marks

        # Overall percentage
        if result.total_maximum > 0:
            result.percentage = _round2(
                (result.total_obtained / result.total_maximum) * Decimal('100')
            )
        else:
            result.percentage = Decimal('0')

        # Overall grade
        result.overall_grade = self.grading_service.get_grade_for_percentage(
            self.grading_version,
            result.percentage,
            ranges=self._get_grade_ranges(),
        )

        # Determine result status using the grading version's pass/fail criteria
        passing_percentage = _d(self.grading_version.passing_percentage)
        require_all_subjects_pass = self.grading_version.require_all_subjects_pass
        if all_absent:
            result.result_status = ResultStatus.ABSENT
        elif (
            result.percentage < passing_percentage
            or (require_all_subjects_pass and any_fail)
        ):
            result.result_status = ResultStatus.FAIL
        else:
            result.result_status = ResultStatus.PASS

        return result

    def calculate_all_results(self, examination) -> List[StudentCalculationResult]:
        """Calculate results for all enrolled students in an examination."""
        from apps.students.models import StudentEnrollment
        from common.constants import EnrollmentStatus

        enrollments = list(
            StudentEnrollment.objects.filter(
                academic_year=examination.academic_year,
                academic_class=examination.academic_class,
                enrollment_status=EnrollmentStatus.ACTIVE,
            ).select_related('student')
        )
        if not enrollments:
            return []

        exam_subjects = list(
            ExaminationSubject.objects.filter(examination=examination)
            .select_related('subject')
        )

        # Preload all marks (and their adjustments) for the enrolled students
        # in two queries instead of querying once per student and subject.
        student_ids = [enrollment.student_id for enrollment in enrollments]
        marks = (
            Mark.objects
            .filter(
                examination_subject__in=exam_subjects,
                student_id__in=student_ids,
                attempt_number=1,
            )
            .prefetch_related('adjustments')
        )
        marks_by_student = {}
        for mark in marks:
            marks_by_student.setdefault(str(mark.student_id), {})[
                str(mark.examination_subject_id)
            ] = mark

        results = []
        for enrollment in enrollments:
            student_result = self.calculate_student_result(
                enrollment.student,
                examination,
                exam_subjects=exam_subjects,
                marks_by_subject=marks_by_student.get(
                    str(enrollment.student_id), {}
                ),
            )
            results.append(student_result)

        return results
