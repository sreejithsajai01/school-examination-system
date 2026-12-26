"""End-to-end API workflow tests for the School Examination System."""
from datetime import date
from decimal import Decimal

import pytest
from rest_framework.test import APIClient

from apps.academics.models import AcademicYear, Class as AcademicClass, Section
from apps.accounts.models import User
from apps.examinations.models import Examination, ExaminationSubject
from apps.grading.models import GradingScheme, GradingVersion, GradeRange
from apps.grading.services import GradingService
from apps.marks.models import Mark
from apps.results.calculators import ResultCalculator
from apps.results.models import ResultPublication
from apps.students.models import Student, StudentEnrollment
from apps.subjects.models import Subject
from common.constants import (
    AcademicYearStatus,
    AttendanceStatus,
    EnrollmentStatus,
    ExaminationStatus,
    ExaminationType,
    GenderChoices,
    GradingVersionStatus,
    ResultStatus,
    StudentStatus,
    UserRole,
)


@pytest.fixture
def api():
    return APIClient()


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        username="testadmin",
        email="testadmin@school.test",
        password="testpass123",
        role=UserRole.ADMIN,
        first_name="Test",
        last_name="Admin",
        is_staff=True,
        is_superuser=True,
    )


@pytest.fixture
def reference_data(db):
    year = AcademicYear.objects.create(
        name="2025-2026",
        start_date=date(2025, 4, 1),
        end_date=date(2026, 3, 31),
        status=AcademicYearStatus.ACTIVE,
    )
    klass = AcademicClass.objects.create(name="Grade 10")
    section = Section.objects.create(academic_class=klass, name="A")
    subject = Subject.objects.create(name="Mathematics", subject_code="MATH101")

    scheme = GradingScheme.objects.create(
        name="Standard Grading", academic_year=year, description="Test scheme"
    )
    version = GradingVersion.objects.create(
        grading_scheme=scheme, version_number=1, status=GradingVersionStatus.ACTIVE
    )
    for grade, lo, hi in [
        ("A+", 90, 100), ("A", 80, 89), ("B", 70, 79),
        ("C", 60, 69), ("D", 50, 59), ("F", 0, 49),
    ]:
        GradeRange.objects.create(
            grading_version=version,
            minimum_percentage=Decimal(lo),
            maximum_percentage=Decimal(hi),
            grade=grade,
        )

    return {
        "year": year,
        "class": klass,
        "section": section,
        "subject": subject,
        "grading_version": version,
    }


def auth_client(api, admin_user):
    resp = api.post(
        "/api/v1/auth/login/",
        {"username": "testadmin", "password": "testpass123"},
        format="json",
    )
    assert resp.status_code == 200, resp.content
    api.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.json()['access']}")
    return api


# ── Authentication ──────────────────────────────────────────────────────────

def test_login_returns_tokens_and_user(api, admin_user):
    resp = api.post(
        "/api/v1/auth/login/",
        {"username": "testadmin", "password": "testpass123"},
        format="json",
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["access"] and data["refresh"]
    assert data["user"]["username"] == "testadmin"
    assert data["user"]["role"] == UserRole.ADMIN
    assert "password" not in data["user"]


def test_login_invalid_credentials_returns_consistent_error(api, admin_user):
    resp = api.post(
        "/api/v1/auth/login/",
        {"username": "testadmin", "password": "wrong"},
        format="json",
    )
    assert resp.status_code == 400
    data = resp.json()
    assert data["success"] is False
    assert data["status_code"] == 400
    assert "message" in data and "errors" in data


def test_me_get_and_patch_profile(api, admin_user):
    auth_client(api, admin_user)

    resp = api.get("/api/v1/auth/me/")
    assert resp.status_code == 200
    assert resp.json()["username"] == "testadmin"

    resp = api.patch(
        "/api/v1/auth/me/",
        {"first_name": "Updated", "last_name": "Name", "email": "updated@school.test"},
        format="json",
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["first_name"] == "Updated"
    assert body["full_name"] == "Updated Name"
    assert body["email"] == "updated@school.test"


def test_unauthenticated_request_is_rejected(api, db):
    resp = api.get("/api/v1/students/")
    assert resp.status_code == 401
    assert resp.json()["success"] is False


def test_admin_can_manage_users_and_teacher_is_forbidden(api, admin_user):
    auth_client(api, admin_user)

    resp = api.get("/api/v1/auth/users/")
    assert resp.status_code == 200
    assert len(resp.json()) == 1

    resp = api.post(
        "/api/v1/auth/users/",
        {
            "username": "newteacher",
            "email": "newteacher@school.test",
            "password": "teacherpass1",
            "first_name": "New",
            "last_name": "Teacher",
            "role": "TEACHER",
        },
        format="json",
    )
    assert resp.status_code == 201, resp.content
    new_user_id = resp.json()["id"]
    assert resp.json()["role"] == "TEACHER"

    # Admin cannot deactivate themselves but can deactivate others
    resp = api.patch(f"/api/v1/auth/users/{admin_user.id}/", {"is_active": False}, format="json")
    assert resp.status_code == 400
    resp = api.patch(f"/api/v1/auth/users/{new_user_id}/", {"is_active": False}, format="json")
    assert resp.status_code == 200
    assert resp.json()["is_active"] is False

    # Reactivate and verify a teacher gets 403 on user management
    api.patch(f"/api/v1/auth/users/{new_user_id}/", {"is_active": True}, format="json")
    api.credentials()
    resp = api.post(
        "/api/v1/auth/login/",
        {"username": "newteacher", "password": "teacherpass1"},
        format="json",
    )
    assert resp.status_code == 200
    api.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.json()['access']}")
    resp = api.get("/api/v1/auth/users/")
    assert resp.status_code == 403
    assert resp.json()["success"] is False


def test_grade_resolution_handles_decimal_gaps(reference_data):
    """Percentages in gaps between whole-number ranges resolve to the nearest grade."""
    version = reference_data["grading_version"]
    # Ranges include 50-59 (D) and 60-69 (C)
    assert GradingService.get_grade_for_percentage(version, Decimal("59.80")) == "C"
    assert GradingService.get_grade_for_percentage(version, Decimal("59.60")) == "C"
    assert GradingService.get_grade_for_percentage(version, Decimal("59.50")) == "C"
    assert GradingService.get_grade_for_percentage(version, Decimal("59.40")) == "D"
    assert GradingService.get_grade_for_percentage(version, Decimal("59.10")) == "D"
    assert GradingService.get_grade_for_percentage(version, Decimal("60.00")) == "C"
    assert GradingService.get_grade_for_percentage(version, Decimal("59.00")) == "D"


def test_pass_fail_criteria_controls_result_status(reference_data):
    """Overall pass/fail uses the grading version's pass percentage and subject rule."""
    year = reference_data["year"]
    klass = reference_data["class"]
    section = reference_data["section"]
    subject = reference_data["subject"]
    version = reference_data["grading_version"]

    student = Student.objects.create(
        admission_number="CRIT-0001",
        first_name="Criteria",
        last_name="Student",
        date_of_birth=date(2010, 1, 1),
        gender=GenderChoices.MALE,
        guardian_name="Guardian",
        guardian_contact="07000000099",
        status=StudentStatus.ACTIVE,
    )
    StudentEnrollment.objects.create(
        student=student,
        academic_year=year,
        academic_class=klass,
        section=section,
        start_date=date(2025, 4, 1),
        enrollment_status=EnrollmentStatus.ACTIVE,
    )
    exam = Examination.objects.create(
        name="Criteria Exam",
        academic_year=year,
        academic_class=klass,
        examination_type=ExaminationType.UNIT_TEST,
        start_date=date(2025, 6, 1),
        end_date=date(2025, 6, 5),
        status=ExaminationStatus.COMPLETED,
    )
    exam_subject = ExaminationSubject.objects.create(
        examination=exam,
        subject=subject,
        maximum_marks=Decimal("100.00"),
        passing_marks=Decimal("35.00"),
        examination_date=date(2025, 6, 2),
    )
    mark = Mark.objects.create(
        examination_subject=exam_subject,
        student=student,
        original_marks=Decimal("30.00"),
        attendance_status=AttendanceStatus.PRESENT,
        attempt_number=1,
    )

    # Default: 30% is below the 35% pass mark and subject passing marks are required.
    result = ResultCalculator(version).calculate_student_result(student, exam)
    assert result.percentage == Decimal("30.00")
    assert result.result_status == ResultStatus.FAIL

    # Overall threshold only: 30% passes when the threshold is 20% and subject rule is off.
    version.passing_percentage = Decimal("20.00")
    version.require_all_subjects_pass = False
    version.save()
    result = ResultCalculator(version).calculate_student_result(student, exam)
    assert result.result_status == ResultStatus.PASS

    # Requiring all subjects to pass makes the same 30% mark (below 35 passing) fail.
    version.require_all_subjects_pass = True
    version.save()
    result = ResultCalculator(version).calculate_student_result(student, exam)
    assert result.result_status == ResultStatus.FAIL

    # With a 60% mark: 50% overall pass mark passes, 70% overall pass mark fails.
    mark.original_marks = Decimal("60.00")
    mark.save()
    version.require_all_subjects_pass = False
    version.passing_percentage = Decimal("50.00")
    version.save()
    result = ResultCalculator(version).calculate_student_result(student, exam)
    assert result.result_status == ResultStatus.PASS

    version.passing_percentage = Decimal("70.00")
    version.save()
    result = ResultCalculator(version).calculate_student_result(student, exam)
    assert result.result_status == ResultStatus.FAIL


# ── Student transfers / section history ─────────────────────────────────────

def test_student_transfer_preserves_marks_and_logs_section_history(
    api, admin_user, reference_data
):
    auth_client(api, admin_user)
    year = reference_data["year"]
    klass = reference_data["class"]
    section = reference_data["section"]
    subject = reference_data["subject"]

    # Newly created classes/sections are available from the lookup endpoints
    resp = api.post("/api/v1/classes/", {"name": "Grade 11"}, format="json")
    assert resp.status_code == 201, resp.content
    new_class = resp.json()
    resp = api.post(
        "/api/v1/sections/",
        {"academic_class": new_class["id"], "name": "B"},
        format="json",
    )
    assert resp.status_code == 201, resp.content
    new_section = resp.json()

    resp = api.get("/api/v1/classes/?page_size=200")
    assert resp.status_code == 200
    assert {c["id"] for c in resp.json()["results"]} >= {
        str(klass.id), new_class["id"],
    }
    resp = api.get(f"/api/v1/sections/?academic_class={new_class['id']}&page_size=200")
    assert resp.status_code == 200
    assert [s["id"] for s in resp.json()["results"]] == [new_section["id"]]

    # Create a student
    resp = api.post(
        "/api/v1/students/",
        {
            "admission_number": "TRANSFER-0001",
            "first_name": "Transfer",
            "last_name": "Student",
            "date_of_birth": "2010-03-04",
            "gender": "MALE",
            "guardian_name": "Parent Student",
            "guardian_contact": "07000000002",
            "status": "ACTIVE",
        },
        format="json",
    )
    assert resp.status_code == 201, resp.content
    student_id = resp.json()["id"]

    # Enrollment rejects a section that belongs to a different class
    resp = api.post(
        f"/api/v1/students/{student_id}/enrollments/",
        {
            "academic_year": str(year.id),
            "academic_class": str(klass.id),
            "section": new_section["id"],
            "start_date": "2025-04-01",
        },
        format="json",
    )
    assert resp.status_code == 400, resp.content
    assert "section does not belong" in resp.json()["detail"].lower()

    resp = api.post(
        f"/api/v1/students/{student_id}/enrollments/",
        {
            "academic_year": str(year.id),
            "academic_class": str(klass.id),
            "section": str(section.id),
            "start_date": "2025-04-01",
        },
        format="json",
    )
    assert resp.status_code == 201, resp.content
    old_enrollment_id = resp.json()["id"]

    # Examination, subject, and mark for the student
    resp = api.post(
        "/api/v1/examinations/",
        {
            "name": "Transfer Exam",
            "academic_year": str(year.id),
            "academic_class": str(klass.id),
            "examination_type": ExaminationType.UNIT_TEST,
            "start_date": "2025-09-10",
            "end_date": "2025-09-20",
            "status": ExaminationStatus.SCHEDULED,
        },
        format="json",
    )
    assert resp.status_code == 201, resp.content
    exam_id = resp.json()["id"]
    resp = api.post(
        f"/api/v1/examinations/{exam_id}/subjects/",
        {
            "subject": str(subject.id),
            "maximum_marks": "100.00",
            "passing_marks": "35.00",
            "examination_date": "2025-09-12",
        },
        format="json",
    )
    assert resp.status_code == 201, resp.content
    exam_subject_id = resp.json()["id"]
    resp = api.post(
        "/api/v1/marks/bulk-entry/",
        {
            "marks": [
                {
                    "examination_subject": exam_subject_id,
                    "student": student_id,
                    "original_marks": "78.50",
                    "attendance_status": "PRESENT",
                    "attempt_number": 1,
                }
            ]
        },
        format="json",
    )
    assert resp.status_code == 200, resp.content
    mark_id = resp.json()[0]["id"]

    # Transfer rejects a section from the wrong class
    resp = api.post(
        f"/api/v1/students/{student_id}/transfer/",
        {
            "new_class": str(new_class["id"]),
            "new_section": str(section.id),
            "academic_year": str(year.id),
            "transfer_date": "2025-06-15",
        },
        format="json",
    )
    assert resp.status_code == 400, resp.content

    # Transfer to the new class/section
    resp = api.post(
        f"/api/v1/students/{student_id}/transfer/",
        {
            "new_class": new_class["id"],
            "new_section": new_section["id"],
            "academic_year": str(year.id),
            "transfer_date": "2025-06-15",
        },
        format="json",
    )
    assert resp.status_code == 200, resp.content
    assert resp.json()["enrollment_status"] == "ACTIVE"
    assert resp.json()["class_name"] == "Grade 11"
    assert resp.json()["section_name"] == "B"

    # Old enrollment is preserved as transferred history
    resp = api.get(f"/api/v1/students/{student_id}/enrollments/")
    assert resp.status_code == 200
    enrollments = resp.json()
    assert len(enrollments) == 2
    old_enrollment = next(e for e in enrollments if e["id"] == old_enrollment_id)
    assert old_enrollment["enrollment_status"] == "TRANSFERRED"
    assert old_enrollment["end_date"] == "2025-06-15"
    assert old_enrollment["class_name"] == "Grade 10"
    assert old_enrollment["section_name"] == "A"

    # Exam marks are untouched by the class/section change
    resp = api.get(f"/api/v1/marks/?examination_subject__examination={exam_id}")
    assert resp.status_code == 200
    marks = resp.json()["results"]
    assert len(marks) == 1
    assert marks[0]["id"] == mark_id
    assert Decimal(marks[0]["original_marks"]) == Decimal("78.50")
    assert Mark.objects.filter(id=mark_id, student_id=student_id).count() == 1

    # Current enrollment and personal profile edits also preserve marks
    resp = api.get(f"/api/v1/students/{student_id}/")
    assert resp.json()["current_enrollment"]["class_name"] == "Grade 11"
    assert resp.json()["current_enrollment"]["section_name"] == "B"
    resp = api.patch(
        f"/api/v1/students/{student_id}/",
        {"first_name": "Updated"},
        format="json",
    )
    assert resp.status_code == 200, resp.content
    assert resp.json()["current_enrollment"]["section_name"] == "B"
    assert Mark.objects.filter(id=mark_id).exists()

    # Section-change history/log includes readable names, actor, and dates
    resp = api.get(f"/api/v1/students/{student_id}/section-history/")
    assert resp.status_code == 200, resp.content
    history = resp.json()
    actions = [item["action"] for item in history]
    assert "ENROLL" in actions and "TRANSFER" in actions
    transfer_log = next(item for item in history if item["action"] == "TRANSFER")
    assert transfer_log["from_class"] == "Grade 10"
    assert transfer_log["from_section"] == "A"
    assert transfer_log["to_class"] == "Grade 11"
    assert transfer_log["to_section"] == "B"
    assert transfer_log["changed_by"] == "testadmin"
    assert transfer_log["effective_date"] == "2025-06-15"
    assert "Grade 11 / B" in transfer_log["reason"]
    enroll_log = next(item for item in history if item["action"] == "ENROLL")
    assert enroll_log["from_class"] is None
    assert enroll_log["to_class"] == "Grade 10"
    assert enroll_log["to_section"] == "A"

    # Audit log stores old/new place details and username
    resp = api.get("/api/v1/audit-logs/?action=TRANSFER&page_size=200")
    assert resp.status_code == 200
    logs = resp.json()["results"]
    assert any(
        log["entity_type"] == "Student"
        and log["entity_id"] == student_id
        and log["username"] == "testadmin"
        and log["old_data"]["class_name"] == "Grade 10"
        and log["new_data"]["section_name"] == "B"
        for log in logs
    )


# ── Full workflow ──────────────────────────────────────────────────────────

def test_full_examination_workflow(api, admin_user, reference_data):
    auth_client(api, admin_user)
    year = reference_data["year"]
    klass = reference_data["class"]
    section = reference_data["section"]
    subject = reference_data["subject"]
    grading_version = reference_data["grading_version"]

    # 1. Create student
    resp = api.post(
        "/api/v1/students/",
        {
            "admission_number": "TEST-0001",
            "first_name": "Alice",
            "last_name": "Wonder",
            "date_of_birth": "2010-05-10",
            "gender": "FEMALE",
            "guardian_name": "Parent Wonder",
            "guardian_contact": "07000000001",
            "status": "ACTIVE",
        },
        format="json",
    )
    assert resp.status_code == 201, resp.content
    student_id = resp.json()["id"]
    assert resp.json()["full_name"] == "Alice Wonder"

    # 2. Enroll student
    resp = api.post(
        f"/api/v1/students/{student_id}/enrollments/",
        {
            "academic_year": str(year.id),
            "academic_class": str(klass.id),
            "section": str(section.id),
            "start_date": "2025-04-01",
        },
        format="json",
    )
    assert resp.status_code == 201, resp.content
    assert resp.json()["enrollment_status"] == "ACTIVE"

    # Enrolled-in info is exposed on the list endpoint and filterable by class
    resp = api.get(f"/api/v1/students/?academic_class={klass.id}&status=ACTIVE")
    assert resp.status_code == 200
    assert resp.json()["count"] == 1
    listed = resp.json()["results"][0]
    assert listed["current_enrollment"]["class_name"] == "Grade 10"
    assert listed["current_enrollment"]["section_name"] == "A"

    # 3. Create examination
    resp = api.post(
        "/api/v1/examinations/",
        {
            "name": "Mid Term 2025",
            "academic_year": str(year.id),
            "academic_class": str(klass.id),
            "examination_type": ExaminationType.UNIT_TEST,
            "start_date": "2025-09-10",
            "end_date": "2025-09-20",
            "status": ExaminationStatus.SCHEDULED,
        },
        format="json",
    )
    assert resp.status_code == 201, resp.content
    exam_id = resp.json()["id"]

    # 4. Add examination subject
    resp = api.post(
        f"/api/v1/examinations/{exam_id}/subjects/",
        {
            "subject": str(subject.id),
            "maximum_marks": "100.00",
            "passing_marks": "35.00",
            "examination_date": "2025-09-12",
        },
        format="json",
    )
    assert resp.status_code == 201, resp.content
    exam_subject_id = resp.json()["id"]

    resp = api.get(f"/api/v1/examinations/{exam_id}/subjects/")
    assert resp.status_code == 200
    assert len(resp.json()) == 1
    assert resp.json()[0]["subject_name"] == "Mathematics"

    # An unused examination subject can be removed
    temp_subject = Subject.objects.create(
        name="Physics", subject_code="PHY101", description="Temporary subject"
    )
    resp = api.post(
        f"/api/v1/examinations/{exam_id}/subjects/",
        {
            "subject": str(temp_subject.id),
            "maximum_marks": "100.00",
            "passing_marks": "35.00",
        },
        format="json",
    )
    assert resp.status_code == 201, resp.content
    temp_exam_subject_id = resp.json()["id"]
    resp = api.delete(f"/api/v1/examination-subjects/{temp_exam_subject_id}/")
    assert resp.status_code == 204, resp.content
    resp = api.get(f"/api/v1/examinations/{exam_id}/subjects/")
    assert resp.status_code == 200
    assert len(resp.json()) == 1

    # 5. Enter marks (bulk)
    # Marks above the configured maximum are rejected
    resp = api.post(
        "/api/v1/marks/bulk-entry/",
        {
            "marks": [
                {
                    "examination_subject": exam_subject_id,
                    "student": student_id,
                    "original_marks": "101.00",
                    "attendance_status": "PRESENT",
                    "attempt_number": 1,
                }
            ]
        },
        format="json",
    )
    assert resp.status_code == 400, resp.content
    assert "maximum marks" in resp.json()["detail"].lower()

    resp = api.post(
        "/api/v1/marks/bulk-entry/",
        {
            "marks": [
                {
                    "examination_subject": exam_subject_id,
                    "student": student_id,
                    "original_marks": "85.00",
                    "attendance_status": "PRESENT",
                    "attempt_number": 1,
                }
            ]
        },
        format="json",
    )
    assert resp.status_code == 200, resp.content
    mark = resp.json()[0]
    assert mark["student"] == student_id
    mark_id = mark["id"]

    # Marks can be listed for the selected examination (used by Marks Entry)
    resp = api.get(f"/api/v1/marks/?examination_subject__examination={exam_id}")
    assert resp.status_code == 200
    assert resp.json()["count"] == 1

    # A subject with marks already entered cannot be removed
    resp = api.delete(f"/api/v1/examination-subjects/{exam_subject_id}/")
    assert resp.status_code == 400, resp.content
    assert "cannot remove" in resp.json()["detail"].lower()

    # 6. Calculate preview
    resp = api.post(
        "/api/v1/results/publications/calculate/",
        {
            "examination_id": exam_id,
            "grading_version_id": str(grading_version.id),
        },
        format="json",
    )
    assert resp.status_code == 200, resp.content
    preview = resp.json()["results"]
    assert len(preview) == 1
    assert preview[0]["student_id"] == student_id
    assert preview[0]["student_name"] == "Alice Wonder"
    assert preview[0]["admission_number"] == "TEST-0001"

    # 7. Publish results
    resp = api.post(
        "/api/v1/results/publications/publish/",
        {
            "examination_id": exam_id,
            "grading_version_id": str(grading_version.id),
        },
        format="json",
    )
    assert resp.status_code == 201, resp.content
    publication = resp.json()
    assert publication["publication_status"] == "PUBLISHED"
    assert publication["student_count"] == 1
    publication_id = publication["id"]

    # 8. View published student results
    resp = api.get(f"/api/v1/results/publications/{publication_id}/student-results/")
    assert resp.status_code == 200, resp.content
    results = resp.json()
    assert len(results) == 1
    assert results[0]["student"] == student_id
    assert results[0]["result_status"] == "PASS"
    assert results[0]["overall_grade"] == "A"
    assert Decimal(results[0]["percentage"]) == Decimal("85.00")

    resp = api.get("/api/v1/results/student-results/")
    assert resp.status_code == 200
    assert resp.json()["count"] == 1

    result_id = resp.json()["results"][0]["id"]
    resp = api.get(f"/api/v1/results/student-results/{result_id}/")
    assert resp.status_code == 200
    assert len(resp.json()["subject_details"]) == 1

    # 9. Grace marks and recalculate
    resp = api.post(
        f"/api/v1/marks/{mark_id}/grace/",
        {"grace_marks": "5.00", "reason": "Moderation"},
        format="json",
    )
    assert resp.status_code == 200, resp.content
    graced = resp.json()
    # Grace is stored as a separate adjustment; the original mark is untouched
    assert Decimal(graced["original_marks"]) == Decimal("85.00")
    assert len(graced["adjustments"]) == 1
    adj = graced["adjustments"][0]
    assert adj["adjustment_type"] == "GRACE"
    assert Decimal(adj["adjustment_marks"]) == Decimal("5.00")
    assert adj["reason"] == "Moderation"
    assert adj["approved_by"] == str(admin_user.id)
    assert adj["approved_by_username"] == "testadmin"

    # Active publication is flagged for recalculation after the grace adjustment
    resp = api.get(f"/api/v1/results/publications/{publication_id}/")
    assert resp.status_code == 200
    assert resp.json()["publication_status"] == "REQUIRES_RECALCULATION"

    # Negative grace and grace exceeding the configured maximum are rejected
    resp = api.post(
        f"/api/v1/marks/{mark_id}/grace/",
        {"grace_marks": "-1.00", "reason": "Invalid"},
        format="json",
    )
    assert resp.status_code == 400
    # 85 original + 5 existing + 20 new = 110 > 100 maximum
    resp = api.post(
        f"/api/v1/marks/{mark_id}/grace/",
        {"grace_marks": "20.00", "reason": "Too much"},
        format="json",
    )
    assert resp.status_code == 400
    assert "maximum marks" in resp.json()["detail"]

    resp = api.post(
        f"/api/v1/results/publications/{publication_id}/recalculate/",
        {"grading_version_id": str(grading_version.id)},
        format="json",
    )
    assert resp.status_code == 200, resp.content
    new_pub = resp.json()
    assert new_pub["version_number"] == 2

    # Recalculated results include the grace adjustment (85 + 5 = 90%)
    resp = api.get(f"/api/v1/results/publications/{new_pub['id']}/student-results/")
    assert resp.status_code == 200, resp.content
    recalculated = resp.json()
    assert len(recalculated) == 1
    assert Decimal(recalculated[0]["percentage"]) == Decimal("90.00")
    assert recalculated[0]["overall_grade"] == "A+"
    detail = api.get(f"/api/v1/results/student-results/{recalculated[0]['id']}/").json()
    assert Decimal(detail["subject_details"][0]["original_marks"]) == Decimal("85.00")
    assert Decimal(detail["subject_details"][0]["adjustment_marks"]) == Decimal("5.00")
    assert Decimal(detail["subject_details"][0]["obtained_marks"]) == Decimal("90.00")

    # 10. Post-publication mark correction: stored as a CORRECTION adjustment
    # relative to the current effective mark (85 original + 5 grace = 90 -> 92)
    resp = api.post(
        f"/api/v1/marks/{mark_id}/correct/",
        {"new_marks": "92.00", "reason": "Script re-evaluation"},
        format="json",
    )
    assert resp.status_code == 200, resp.content
    corrected = resp.json()
    assert Decimal(corrected["original_marks"]) == Decimal("85.00")
    types = {a["adjustment_type"]: a for a in corrected["adjustments"]}
    assert Decimal(types["CORRECTION"]["adjustment_marks"]) == Decimal("2.00")
    assert types["CORRECTION"]["reason"] == "Script re-evaluation"

    # The active v2 publication is flagged for recalculation after correction
    resp = api.get(f"/api/v1/results/publications/{new_pub['id']}/")
    assert resp.status_code == 200
    assert resp.json()["publication_status"] == "REQUIRES_RECALCULATION"

    resp = api.post(
        f"/api/v1/results/publications/{new_pub['id']}/recalculate/",
        {"grading_version_id": str(grading_version.id)},
        format="json",
    )
    assert resp.status_code == 200, resp.content
    third_pub = resp.json()
    assert third_pub["version_number"] == 3
    resp = api.get(f"/api/v1/results/publications/{third_pub['id']}/student-results/")
    assert resp.status_code == 200, resp.content
    third_result = resp.json()[0]
    assert Decimal(third_result["percentage"]) == Decimal("92.00")
    assert third_result["overall_grade"] == "A+"

    resp = api.get(f"/api/v1/marks/{mark_id}/history/")
    assert resp.status_code == 200
    assert resp.json()[0]["reason"] == "Script re-evaluation"

    # Pass/fail criteria are configurable on the grading version
    resp = api.patch(
        f"/api/v1/grading-versions/{grading_version.id}/",
        {"passing_percentage": "95.00", "require_all_subjects_pass": False},
        format="json",
    )
    assert resp.status_code == 200, resp.content
    assert Decimal(resp.json()["passing_percentage"]) == Decimal("95.00")
    assert resp.json()["require_all_subjects_pass"] is False
    resp = api.post(
        "/api/v1/results/publications/calculate/",
        {
            "examination_id": exam_id,
            "grading_version_id": str(grading_version.id),
        },
        format="json",
    )
    assert resp.status_code == 200, resp.content
    assert resp.json()["results"][0]["result_status"] == "FAIL"

    resp = api.patch(
        f"/api/v1/grading-versions/{grading_version.id}/",
        {"passing_percentage": "101.00"},
        format="json",
    )
    assert resp.status_code == 400, resp.content
    # Restore criteria for remaining recalculation checks
    api.patch(
        f"/api/v1/grading-versions/{grading_version.id}/",
        {"passing_percentage": "35.00", "require_all_subjects_pass": True},
        format="json",
    )

    # Publishing is blocked while any publication is active or awaiting recalculation
    ResultPublication.objects.filter(id=third_pub["id"]).update(
        publication_status="REQUIRES_RECALCULATION"
    )
    resp = api.post(
        "/api/v1/results/publications/publish/",
        {
            "examination_id": exam_id,
            "grading_version_id": str(grading_version.id),
        },
        format="json",
    )
    assert resp.status_code == 400, resp.content
    assert "active publication" in resp.json()["detail"].lower()

    # Recalculating an older publication uses the next free version (v4) and
    # supersedes all previously active versions instead of hitting a version collision.
    resp = api.post(
        f"/api/v1/results/publications/{publication_id}/recalculate/",
        {"grading_version_id": str(grading_version.id)},
        format="json",
    )
    assert resp.status_code == 200, resp.content
    fourth_pub = resp.json()
    assert fourth_pub["version_number"] == 4
    assert fourth_pub["publication_status"] == "PUBLISHED"
    for old_id in (publication_id, third_pub["id"]):
        old = api.get(f"/api/v1/results/publications/{old_id}/").json()
        assert old["publication_status"] == "SUPERSEDED"

    # Publications can be deleted
    resp = api.delete(f"/api/v1/results/publications/{publication_id}/")
    assert resp.status_code == 204, resp.content
    resp = api.get(f"/api/v1/results/publications/{publication_id}/")
    assert resp.status_code == 404

    # 11. Audit log records the workflow actions
    resp = api.get("/api/v1/audit-logs/?page_size=200")
    assert resp.status_code == 200
    logs = resp.json()["results"]
    actions = {log["action"] for log in logs}
    assert {
        "CREATE", "UPDATE", "MARK_UPDATE", "GRACE", "CORRECTION",
        "PUBLISH", "RECALCULATE", "DELETE",
    } <= actions
    assert any(
        log["action"] == "PUBLISH" and log["username"] == "testadmin"
        for log in logs
    )
