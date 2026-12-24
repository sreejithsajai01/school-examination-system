"""End-to-end API workflow tests for the School Examination System."""
from datetime import date
from decimal import Decimal

import pytest
from rest_framework.test import APIClient

from apps.academics.models import AcademicYear, Class as AcademicClass, Section
from apps.accounts.models import User
from apps.grading.models import GradingScheme, GradingVersion, GradeRange
from apps.subjects.models import Subject
from common.constants import (
    AcademicYearStatus,
    ExaminationStatus,
    ExaminationType,
    GradingVersionStatus,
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

    # 5. Enter marks (bulk)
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

    resp = api.post(
        f"/api/v1/results/publications/{publication_id}/recalculate/",
        {"grading_version_id": str(grading_version.id)},
        format="json",
    )
    assert resp.status_code == 200, resp.content
    new_pub = resp.json()
    assert new_pub["version_number"] == 2

    # 10. Audit log is reachable
    resp = api.get("/api/v1/audit-logs/")
    assert resp.status_code == 200
    assert "results" in resp.json()
