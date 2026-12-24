"""System-wide constants."""


class UserRole:
    ADMIN = 'ADMIN'
    TEACHER = 'TEACHER'
    EXAM_CONTROLLER = 'EXAM_CONTROLLER'
    PRINCIPAL = 'PRINCIPAL'

    CHOICES = [
        (ADMIN, 'Admin'),
        (TEACHER, 'Teacher'),
        (EXAM_CONTROLLER, 'Exam Controller'),
        (PRINCIPAL, 'Principal'),
    ]


class AcademicYearStatus:
    ACTIVE = 'ACTIVE'
    INACTIVE = 'INACTIVE'
    ARCHIVED = 'ARCHIVED'

    CHOICES = [
        (ACTIVE, 'Active'),
        (INACTIVE, 'Inactive'),
        (ARCHIVED, 'Archived'),
    ]


class StudentStatus:
    ACTIVE = 'ACTIVE'
    INACTIVE = 'INACTIVE'
    TRANSFERRED = 'TRANSFERRED'

    CHOICES = [
        (ACTIVE, 'Active'),
        (INACTIVE, 'Inactive'),
        (TRANSFERRED, 'Transferred'),
    ]


class EnrollmentStatus:
    ACTIVE = 'ACTIVE'
    CLOSED = 'CLOSED'
    TRANSFERRED = 'TRANSFERRED'

    CHOICES = [
        (ACTIVE, 'Active'),
        (CLOSED, 'Closed'),
        (TRANSFERRED, 'Transferred'),
    ]


class GenderChoices:
    MALE = 'MALE'
    FEMALE = 'FEMALE'
    OTHER = 'OTHER'

    CHOICES = [
        (MALE, 'Male'),
        (FEMALE, 'Female'),
        (OTHER, 'Other'),
    ]


class ExaminationType:
    UNIT_TEST = 'UNIT_TEST'
    FIRST_TERM = 'FIRST_TERM'
    SECOND_TERM = 'SECOND_TERM'
    ANNUAL = 'ANNUAL'
    SUPPLEMENTARY = 'SUPPLEMENTARY'
    OTHER = 'OTHER'

    CHOICES = [
        (UNIT_TEST, 'Unit Test'),
        (FIRST_TERM, 'First Term'),
        (SECOND_TERM, 'Second Term'),
        (ANNUAL, 'Annual'),
        (SUPPLEMENTARY, 'Supplementary'),
        (OTHER, 'Other'),
    ]


class ExaminationStatus:
    DRAFT = 'DRAFT'
    SCHEDULED = 'SCHEDULED'
    ONGOING = 'ONGOING'
    COMPLETED = 'COMPLETED'
    PUBLISHED = 'PUBLISHED'

    CHOICES = [
        (DRAFT, 'Draft'),
        (SCHEDULED, 'Scheduled'),
        (ONGOING, 'Ongoing'),
        (COMPLETED, 'Completed'),
        (PUBLISHED, 'Published'),
    ]


class AttendanceStatus:
    PRESENT = 'PRESENT'
    ABSENT = 'ABSENT'
    EXEMPTED = 'EXEMPTED'

    CHOICES = [
        (PRESENT, 'Present'),
        (ABSENT, 'Absent'),
        (EXEMPTED, 'Exempted'),
    ]


class AdjustmentType:
    GRACE = 'GRACE'
    CORRECTION = 'CORRECTION'

    CHOICES = [
        (GRACE, 'Grace'),
        (CORRECTION, 'Correction'),
    ]


class GradingVersionStatus:
    DRAFT = 'DRAFT'
    ACTIVE = 'ACTIVE'
    ARCHIVED = 'ARCHIVED'

    CHOICES = [
        (DRAFT, 'Draft'),
        (ACTIVE, 'Active'),
        (ARCHIVED, 'Archived'),
    ]


class PublicationStatus:
    DRAFT = 'DRAFT'
    PUBLISHED = 'PUBLISHED'
    SUPERSEDED = 'SUPERSEDED'
    REQUIRES_RECALCULATION = 'REQUIRES_RECALCULATION'

    CHOICES = [
        (DRAFT, 'Draft'),
        (PUBLISHED, 'Published'),
        (SUPERSEDED, 'Superseded'),
        (REQUIRES_RECALCULATION, 'Requires Recalculation'),
    ]


class ResultStatus:
    PASS = 'PASS'
    FAIL = 'FAIL'
    ABSENT = 'ABSENT'
    INCOMPLETE = 'INCOMPLETE'

    CHOICES = [
        (PASS, 'Pass'),
        (FAIL, 'Fail'),
        (ABSENT, 'Absent'),
        (INCOMPLETE, 'Incomplete'),
    ]


class SupplementaryAttemptStatus:
    PENDING = 'PENDING'
    COMPLETED = 'COMPLETED'
    PASSED = 'PASSED'
    FAILED = 'FAILED'

    CHOICES = [
        (PENDING, 'Pending'),
        (COMPLETED, 'Completed'),
        (PASSED, 'Passed'),
        (FAILED, 'Failed'),
    ]


# Minimum pass percentage threshold (default if not specified per subject)
DEFAULT_PASS_PERCENTAGE = 33
