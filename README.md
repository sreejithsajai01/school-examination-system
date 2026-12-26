# School Examination & Result Processing System

A full-stack school examination and result management platform built with **Django REST Framework, React, TypeScript, and PostgreSQL (Neon)**. The system manages academic years, student enrollments and transfers, examinations, subject-wise marks, grading schemes, supplementary examinations, versioned result publication, and historical academic records.

The primary focus is **data accuracy, historical record preservation, configurable examination rules, and secure, auditable result processing**.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Key Features](#key-features)
3. [Technology Stack](#technology-stack)
4. [System Architecture](#system-architecture)
5. [Project Structure](#project-structure)
6. [Database Design](#database-design)
7. [Business Rules](#business-rules)
8. [User Roles and Permissions](#user-roles-and-permissions)
9. [Getting Started](#getting-started)
10. [Environment Configuration](#environment-configuration)
11. [Database Setup](#database-setup)
12. [Running the Application](#running-the-application)
13. [Running with Docker](#running-with-docker)
14. [API Documentation](#api-documentation)
15. [Frontend Modules](#frontend-modules)
16. [Testing](#testing)
17. [Security and Data Integrity](#security-and-data-integrity)
18. [Deployment](#deployment)
19. [Future Enhancements](#future-enhancements)
20. [Author](#author)
21. [Project Status](#project-status)

---

## Project Overview

The School Examination & Result Processing System is designed to manage the complete examination lifecycle of an educational institution.

Traditional examination systems struggle when students change classes, examination patterns differ between subjects, grading criteria change, or published results require corrections.

This application addresses those problems with a structured relational schema, modular Django apps, reusable service-layer business logic, configurable grading versions, and version-controlled result publication.

### Main Objectives

- Manage multiple academic years, classes, sections, and students.
- Maintain complete student enrollment and transfer history.
- Configure examinations with independent subject-wise maximum and passing marks.
- Record marks and per-subject attendance status (`PRESENT`, `ABSENT`, `EXEMPTED`).
- Apply grace marks and corrections with reasons, approvals, and audit history.
- Support supplementary examinations and multiple attempts.
- Recalculate results when marks or grading criteria change.
- Preserve previously published results as historical versions.
- Maintain an audit trail of important operations.

---

## Key Features

### 1. Academic Management
- Academic years with active/inactive/archived status.
- Classes and sections (a section belongs to a class).
- Subjects and class–subject assignments.
- Student enrollment per academic year, class, and section.

### 2. Student Management
- Register and update students, including class/section assignment via academic year, class, and section dropdowns.
- Class/section dropdowns load fresh lookup data (`page_size=200` and refetch on open); the section list is mapped to the selected class, so newly added classes appear immediately.
- Enroll students and close/transfer enrollments without overwriting history.
- Transfer students between classes/sections with a recorded transfer date; changing class/section never removes exam marks or results.
- View enrollment history, section-change history/log, and per-student results.

### 3. Examination Management
- Create examinations per academic year and class.
- Assign subjects to examinations, and remove unused examination subjects.
- Independent `maximum_marks` and `passing_marks` per examination subject.
- Examination status tracking and subject count.

### 4. Marks Management
- Subject-wise mark entry and bulk mark entry.
- Attendance stored separately from numeric marks.
- Marks above the configured subject maximum are blocked in the Marks Entry UI (input is clamped to the maximum with an inline warning) and rejected server-side with `400`.
- Server-side validation against maximum marks.
- Mark history for updates and corrections.
- Grace marks and corrections stored as adjustments.

### 5. Grace Marks Management
- Grace marks recorded as a `MarkAdjustment` (`GRACE`); the original mark is never edited.
- Reason and approving user are stored.
- Grace only applies to `PRESENT` marks and is rejected if negative or if it would push the total above the subject's `maximum_marks` (including existing adjustments).
- During result calculation, adjustments are added to the original mark and the obtained mark is capped at the maximum.
- Managed from the frontend **Grace & Corrections** page (`/grace`): select an examination, view original / adjustments / effective marks, apply grace, correct marks, and inspect adjustment + mark history.

### 6. Grading Management
- Grading schemes with multiple versions (`DRAFT`, `ACTIVE`, `ARCHIVED`).
- Percentage ranges mapped to grades and optional grade points.
- Each grading version has configurable pass/fail criteria: overall `passing_percentage` (default `35.00%`) and `require_all_subjects_pass` (default enabled).
- Each `ResultPublication` references the exact grading version used.

### 7. Result Processing
- Preview calculation without persisting (`calculate`); each preview row includes `student_id`, `student_name`, and `admission_number` for display.
- Subject percentage and overall percentage calculation.
- Overall grade and pass/fail/absent status.
- Absent and exempted subject handling.
- Transactional result publication.
- Recalculation creating a new publication version and superseding the previous one.

### 8. Supplementary Examination Management
- Link a supplementary examination to an original examination.
- Record supplementary attempts per student/examination subject.
- Preserve original results.

### 9. Result Correction and History
- Correct marks after publication with a mandatory reason.
- Preserve previous marks in `MarkHistory`.
- Corrections stored as `MarkAdjustment` (`CORRECTION`).
- Recalculate and publish a new result version while keeping the previous publication.
- Available from the Grace & Corrections page (`/grace`) along with adjustment and mark-history views.

### 10. Audit Logging
- Records important mutations with user, action, entity, old/new data, reason, IP address, and timestamp: CRUD (`CREATE`, `UPDATE`, `DELETE`) for students, examinations, subjects, grading, and users; enrollment (`ENROLL`), transfer (`TRANSFER`), bulk marks (`MARK_UPDATE`), grace (`GRACE`), corrections (`CORRECTION`), publishing (`PUBLISH`), recalculation (`RECALCULATE`), and publication deletion (`DELETE`).
- Enrollment/transfer audit entries include readable class/section/year names, student identity, enrollment IDs, and effective dates; the student details page shows this section-change history alongside enrollment history.
- Viewable and filterable through the API and Audit Logs page (`/audit`), including an old → new details column. Earlier activity before this logging coverage is not backfilled.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React 18 |
| Language | TypeScript 5 |
| Build Tool | Vite 5 |
| Styling | Tailwind CSS 3 |
| Routing | React Router 6 |
| API Communication | Axios |
| Server State | TanStack Query 5 |
| Form Management | React Hook Form |
| Validation | Zod |
| Icons | Lucide React |
| Backend | Python 3.12+ |
| Backend Framework | Django (5.x/6.x) |
| REST API | Django REST Framework |
| Authentication | JWT (SimpleJWT) |
| Database | PostgreSQL (Neon or any PostgreSQL) |
| API Documentation | drf-spectacular (OpenAPI/Swagger) |
| Backend Testing | pytest, pytest-django |
| Containerization | Docker, Docker Compose, nginx |
| Version Control | Git and GitHub |

---

## System Architecture

The application follows a **modular monolithic architecture**.

The React frontend communicates with the Django REST API. In development, Vite proxies `/api` to Django. In Docker, nginx serves as the single entry point and proxies `/api/`, `/admin/`, and `/static/` to the backend container.

```text
                 CLIENT (Browser)
                        |
                        v
             React + TypeScript + Vite
                        |
                        v
                REST API  /api/v1/
                        |
                        v
             Django REST Framework
                        |
      +-----------------+------------------+
      |        |        |        |          |
      v        v        v        v          v
  accounts  academics students subjects examinations
      |        |        |        |
      v        v        v        v
    marks   grading   results  supplementary
                        |
                        v
                  audit (cross-cutting)
                        |
                        v
             PostgreSQL (Neon)
```

### Architectural Principles

- Separation of frontend and backend responsibilities.
- App-per-domain modular structure under `backend/apps/`.
- Business logic isolated in service classes (`services.py`) and calculators.
- Centralized exception handling returning consistent JSON error shapes.
- Transaction-safe result publication and enrollment operations.
- Historical data preserved through snapshots, versions, and soft state changes.
- Consistent paginated list responses (`count`, `next`, `previous`, `results`, etc.).
- Server-side authorization and validation.

---

## Project Structure

```text
school-examination-system/
│
├── backend/
│   ├── config/
│   │   ├── settings.py          # Django settings (custom .env loader, Neon DB)
│   │   ├── urls.py              # Root URLs, /api/v1/, schema, health check
│   │   ├── asgi.py
│   │   └── wsgi.py
│   │
│   ├── apps/
│   │   ├── accounts/            # User model, JWT auth, user management
│   │   ├── academics/           # AcademicYear, Class, Section
│   │   ├── students/            # Student, StudentEnrollment, transfers
│   │   ├── subjects/            # Subject, ClassSubject
│   │   ├── examinations/        # Examination, ExaminationSubject
│   │   ├── marks/               # Mark, adjustments, history, validators
│   │   ├── grading/             # GradingScheme, GradingVersion, GradeRange
│   │   ├── results/             # Publications, student results, calculators
│   │   ├── supplementary/       # SupplementaryExam, SupplementaryAttempt
│   │   └── audit/               # AuditLog + AuditService
│   │
│   ├── common/
│   │   ├── constants.py         # Enums/choices used across apps
│   │   ├── exceptions.py        # ServiceError + custom DRF exception handler
│   │   ├── pagination.py        # Standard pagination response
│   │   ├── permissions.py       # Role-based permission classes
│   │   └── utils.py
│   │
│   ├── tests/
│   │   └── test_api_workflow.py # pytest-django API + workflow tests
│   │
│   ├── manage.py
│   ├── requirements.txt
│   ├── pytest.ini
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── .env                     # Local only — never commit
│   └── .env.example
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── common/          # Loader, Modal, Pagination
│   │   │   └── layout/          # DashboardLayout, Sidebar
│   │   ├── contexts/            # AuthContext (JWT + user state)
│   │   ├── pages/
│   │   │   ├── auth/            # Login
│   │   │   ├── dashboard/       # Dashboard
│   │   │   ├── students/        # StudentList, StudentForm, StudentDetails
│   │   │   ├── academics/       # Academic Years / Classes & Sections
│   │   │   ├── subjects/        # Subjects
│   │   │   ├── examinations/    # ExamList, ExamDetails
│   │   │   ├── marks/           # MarksEntry
│   │   │   ├── grading/         # GradingCriteria
│   │   │   ├── results/         # ResultProcessing, PublishedResults, ResultDetails
│   │   │   ├── supplementary/   # SupplementaryExams
│   │   │   ├── audit/           # AuditLogs
│   │   │   ├── users/           # Users & Teachers (admin-only)
│   │   │   └── settings/        # Profile / Settings
│   │   ├── routes/              # ProtectedRoute, GuestRoute
│   │   ├── services/            # Axios API modules (api, auth, student, ...)
│   │   ├── types/               # Shared TypeScript interfaces
│   │   ├── utils/
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   ├── index.css
│   │   └── vite-env.d.ts
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── .env                     # Local only — never commit
│   └── .env.example
│
├── nginx/
│   └── nginx.conf               # Reverse proxy → frontend + backend
│
├── docker-compose.yml           # backend + frontend + nginx
├── install_packages.ps1
├── .gitignore
└── README.md
```

---

## Database Design

PostgreSQL is used with UUID primary keys for domain models, foreign keys, unique constraints, check constraints, and indexes. The database is configured entirely through a single `DATABASE_URL` environment variable.

### Core Entities

| Entity | Table | Responsibility |
|---|---|---|
| User | `accounts_user` | Authentication, role, active status |
| AcademicYear | academics table | Academic year management |
| Class | academics table | School class |
| Section | academics table | Section within a class |
| Student | `students_student` | Student personal/admission info |
| StudentEnrollment | `students_enrollment` | Enrollment history per year/class/section |
| Subject | subjects table | Subject master data |
| ClassSubject | subjects table | Subject assigned to a class |
| Examination | `examinations_examination` | Examination metadata/status |
| ExaminationSubject | `examinations_exam_subject` | Per-subject max/passing marks, date |
| Mark | marks table | Student subject marks + attendance + attempt |
| MarkAdjustment | marks table | Grace (`GRACE`) / correction (`CORRECTION`) |
| MarkHistory | marks table | Previous/updated mark snapshots |
| GradingScheme | grading table | Grading configuration |
| GradingVersion | grading table | Versioned grading criteria |
| GradeRange | grading table | Percentage range → grade mapping |
| ResultPublication | `results_publication` | Versioned publication referencing grading version |
| StudentResult | `results_student_result` | Per-student result snapshot |
| ResultSubjectDetail | `results_subject_detail` | Per-subject result snapshot |
| SupplementaryExam | supplementary table | Supplementary exam linked to original |
| SupplementaryAttempt | supplementary table | Student supplementary attempt |
| AuditLog | audit table | System activity history |

### Important Relationships

- An academic year contains classes/examinations/enrollments.
- A class has multiple sections; a section belongs to one class.
- A student has multiple enrollment records over time; only one `ACTIVE` enrollment per student per academic year (enforced by a partial unique constraint).
- A class can offer multiple subjects through `ClassSubject`.
- An examination belongs to an academic year and class and has multiple `ExaminationSubject` entries.
- Each `ExaminationSubject` defines its own `maximum_marks` and `passing_marks` with check constraints (`maximum_marks > 0`, `passing_marks <= maximum_marks`).
- A mark belongs to an examination subject and a student, with `attempt_number` and attendance status.
- A grading scheme has multiple versions; each version has multiple grade ranges.
- A result publication references one examination and one grading version.
- A student result belongs to a publication and contains subject-level snapshot rows.
- A supplementary exam links an original examination and a supplementary examination.
- A `ResultPublication` can reference the publication it supersedes.

---

## Business Rules

### Student Transfers
A transfer never overwrites previous enrollment data or academic records:

1. The existing active enrollment is closed (`enrollment_status = TRANSFERRED`, `end_date` set).
2. A new active enrollment is created in the destination class/section (the section must belong to the selected class).
3. Existing exam marks, mark adjustments/history, and published results are preserved unchanged.
4. The full enrollment history remains queryable.
5. An audit `TRANSFER` entry records the old and new class/section/year names, enrollment IDs, effective date, actor, and IP address.
6. The student details page displays the section-change history/log from `GET /api/v1/students/{id}/section-history/`.

### Independent Maximum Marks
Maximum and passing marks are configured per `ExaminationSubject`, not assumed to be 100. Marks are validated against the configured maximum for that subject.

### Absence Handling
Attendance is stored separately from numeric marks:

- `PRESENT`
- `ABSENT`
- `EXEMPTED`

An absent student is not silently stored as a normal numeric zero. Absent subjects count toward overall maximum marks and mark the result as fail/absent according to calculation rules; exempted subjects are excluded from totals.

### Grace Marks
Grace marks are recorded as adjustments rather than overwriting the original mark:

- **Original marks preserved** — `POST /api/v1/marks/{id}/grace/` only creates a `MarkAdjustment`; `Mark.original_marks` is left unchanged.
- **Adjustment amount stored** — `adjustment_type = GRACE` and `adjustment_marks` hold the amount.
- **Reason required** — a non-blank `reason` is required by `GraceMarkSerializer`.
- **Approving user recorded** — `approved_by` is set to the authenticated user making the request (returned as `approved_by` / `approved_by_username`).
- **Validated/capped against configured maximum** — only `PRESENT` marks are eligible; negative grace is rejected; the request returns `400` if `original_marks + existing adjustments + grace_marks` exceeds the subject's `maximum_marks` (from `ExaminationSubject`, not a hard-coded 100). During result calculation, all adjustments are summed with the original mark, capped at the subject maximum, and floored at `0`.
- **Workflow** — the frontend **Grace & Corrections** page (`/grace`) lists marks for the selected examination with original marks, adjustments, and effective marks. Grace, Correct, and History actions open modals with required reason validation, approver display, and API error messages. After grace/correction, any active `PUBLISHED` result for that examination becomes `REQUIRES_RECALCULATION`, so the publication page shows the recalculation control.

Request body:

```json
{ "grace_marks": "5.00", "reason": "Moderation" }
```

### Result Calculation
```text
Subject Percentage = (Obtained Marks / Maximum Marks) × 100

Overall Percentage = (Total Eligible Obtained Marks / Total Eligible Maximum Marks) × 100
```

- Adjustments (grace/corrections) are added to original marks for `PRESENT` subjects; obtained marks are capped at the subject maximum and floored at `0`.
- Percentages are rounded to 2 decimal places (`ROUND_HALF_UP`).
- Grades are resolved from the selected grading version's ranges. If a percentage falls in a decimal gap between two ranges (e.g. `59.60%` with ranges `50–59` and `60–69`), the nearest range within `0.50` is used (`59.60`/`59.80`/`59.50` → higher grade `B`; `59.40` → lower grade `C+`), with exact `0.50` ties rounding to the higher grade. Percentages further than `0.50` from every range remain `N/A`.
- Overall result status:
  - `ABSENT` when all counted subjects are absent.
  - `FAIL` when overall percentage is below the grading version's `passing_percentage`, or (when `require_all_subjects_pass` is enabled) any subject is below its `ExaminationSubject.passing_marks`.
  - `PASS` otherwise.
- Example: set `passing_percentage = 35` with `require_all_subjects_pass` enabled to fail F-grade students and require each subject pass; set `passing_percentage = 50` with `require_all_subjects_pass` disabled to fail everyone below 50% overall.
- Grade ranges define grade letters only (overall and per-subject); the pass/fail criteria determine overall result status.

### Supplementary Examinations
- Original examination attempts are preserved.
- Supplementary attempts are stored separately and linked to the supplementary examination.
- Original results remain available.

### Published Result Corrections
Published results are never silently overwritten:

1. Verify user permissions.
2. Require a correction reason.
3. Record previous/current and updated marks in `MarkHistory`.
4. Store the difference from the current effective mark (`original + existing adjustments`) as a `CORRECTION` adjustment; `original_marks` is not overwritten.
5. Mark any active `PUBLISHED` result for the examination as `REQUIRES_RECALCULATION`.
6. Recalculate affected results.
7. Publish as a new `ResultPublication` version using the next free version number; all previously active versions are marked `SUPERSEDED`. Publishing is blocked while an active publication exists or is awaiting recalculation — use Recalculate.
8. Publications can be deleted from the Published Results list (cascading their saved student results).

### Grading Changes
Grading criteria changes create new `GradingVersion` records. Existing publications keep referencing the grading version used at publish time; new calculations can use a different version.

---

## User Roles and Permissions

Supported roles (`accounts.User.role`):

| Role | Responsibilities |
|---|---|
| ADMIN | Manage users and system configuration |
| TEACHER | Access permitted student and mark-entry operations |
| EXAM_CONTROLLER | Manage examinations, marks, corrections, and result processing |
| PRINCIPAL | Review results and authorized publication operations |

### Current Enforcement

- All `/api/v1/` endpoints require a valid JWT (`DEFAULT_PERMISSION_CLASSES = IsAuthenticated`) except login and the health check.
- Login (`/api/v1/auth/login/`), token refresh, and `/api/health/` are public.
- User management (`/api/v1/auth/users/`, `/api/v1/auth/users/{id}/`) requires `IsAuthenticated + IsAdmin` (ADMIN role only).
- Frontend navigation hides the “Users & Teachers” entry for non-admin users, but authorization is always enforced by the backend.
- Role-based permission classes (`IsAdmin`, `IsTeacher`, `IsExamController`, `IsPrincipal`, `IsAdminOrExamController`, `IsAdminOrTeacher`, `IsStaffMember`) are available in `common/permissions.py` for finer-grained restrictions.

---

## Getting Started

### Prerequisites

- Python 3.12 or later
- Node.js 20 LTS (or newer) and npm
- PostgreSQL database (Neon recommended; any PostgreSQL server works)
- Git
- Docker Desktop (optional, for containerized deployment)

Verify installations:

```bash
python --version
node --version
npm --version
psql --version
git --version
docker --version
```

### Clone the Repository

```bash
git clone https://github.com/sreejithsajai01/school-examination-system.git
cd school-examination-system
```

---

## Environment Configuration

Create local environment files from the provided examples. **Never commit real secrets.**

### Backend Environment (`backend/.env`)

```env
DEBUG=True
SECRET_KEY=replace-with-a-secure-secret-key
DATABASE_URL=postgresql://user:password@host/database?sslmode=require
ALLOWED_HOSTS=localhost,127.0.0.1,schoolexam.localhost,backend
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,http://schoolexam.localhost,http://localhost
```

Notes:

- `DATABASE_URL` is **required**; Django raises an error on startup if it is missing.
- Neon example: `postgresql://<user>:<password>@<host>/<db>?sslmode=require` (the settings use `sslmode=require` and omit unsupported query options such as `channel_binding`).
- `schoolexam.localhost` and `backend` are needed for the Docker/nginx setup; `backend` is the internal service hostname.
- JWT lifetimes are configured in `backend/config/settings.py` (`ACCESS_TOKEN_LIFETIME = 8 hours`, `REFRESH_TOKEN_LIFETIME = 7 days`, refresh rotation + blacklist enabled).
- A `.env` loader is built into `settings.py`; no external dotenv library is required.

### Frontend Environment (`frontend/.env`)

```env
# Base host of the Django backend (the app appends /api/v1)
# Leave empty when served behind nginx/Docker so requests use relative /api/v1
VITE_API_BASE_URL=
```

Local development example:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

For a deployed API:

```env
VITE_API_BASE_URL=https://your-backend.example.com
```

> Do **not** include `/api/v1` in `VITE_API_BASE_URL`; `frontend/src/services/api.ts` appends it automatically.

---

## Database Setup

The system uses a PostgreSQL database. You can use **Neon** (as in this project) or a local PostgreSQL instance.

### Neon

1. Create a project/database on [Neon](https://neon.tech).
2. Copy the connection string into `backend/.env` as `DATABASE_URL`.
3. Ensure the URL includes `sslmode=require` if not already present.

### Local PostgreSQL (Alternative)

```sql
CREATE DATABASE school_exam_db;
```

Then set:

```env
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/school_exam_db?sslmode=prefer
```

### Install Backend Dependencies

```bash
cd backend
python -m venv venv
```

Activate:

```powershell
# Windows PowerShell
venv\Scripts\Activate.ps1
```

```bash
# Linux / macOS
source venv/bin/activate
```

Install:

```bash
pip install -r requirements.txt
```

### Run Database Migrations

```bash
python manage.py migrate
```

Check status:

```bash
python manage.py check
python manage.py showmigrations
```

### Seed Demo Data (Optional)

The project includes a demo-data command:

```bash
python manage.py seed_data
```

It creates sample academic years, classes/sections, subjects, students, an examination, a grading scheme with ranges, and demo users:

| Username | Password | Role |
|---|---|---|
| `admin` | `admin123` | ADMIN |
| `teacher` | `teacher123` | TEACHER |
| `examcontroller` | `exam123` | EXAM_CONTROLLER |
| `principal` | `principal123` | PRINCIPAL |

> Change or remove these demo credentials before any real deployment.

### Create a Superuser (Alternative to Seeding)

```bash
python manage.py createsuperuser
```

---

## Running the Application

### Start the Backend

From `backend/`:

```bash
python manage.py runserver
```

Backend API: `http://127.0.0.1:8000/`

Health check: `http://127.0.0.1:8000/api/health/`

### Start the Frontend

From `frontend/`:

```bash
npm install
npm run dev
```

Frontend: `http://localhost:5173/`

Vite proxies `/api` requests to `http://127.0.0.1:8000` (configured in `frontend/vite.config.ts`). The frontend reads `VITE_API_BASE_URL` from `frontend/.env`.

### Production Frontend Build

```bash
cd frontend
npm run build
```

Output is written to `frontend/dist/`.

---

## Running with Docker

The project includes a complete Docker setup with three services:

| Service | Container | Purpose |
|---|---|---|
| `backend` | `school_exam_backend` | Django + gunicorn (runs migrations on startup) |
| `frontend` | `school_exam_frontend` | Built React app served by nginx (SPA routing) |
| `nginx` | `school_exam_nginx` | Reverse proxy, exposes port `80` |

PostgreSQL is **not** containerized — the backend connects directly to Neon via `DATABASE_URL` from `backend/.env`.

```bash
docker compose build
docker compose up -d
```

Check status and logs:

```bash
docker compose ps
docker compose logs -f backend
```

Access the application:

- `http://localhost` — works immediately
- `http://schoolexam.localhost` — supported by nginx, but on some systems Windows DNS does not resolve `*.localhost`. If needed, add this entry to `C:\Windows\System32\drivers\etc\hosts` as Administrator:

```text
127.0.0.1 schoolexam.localhost
```

How it works:

- `nginx` serves as the only public port (`80`).
- `/` is proxied to the `frontend` nginx container.
- `/api/` and `/admin/` are proxied to the Django backend on port `8000`.
- `/static/` is served from the shared `static_files` volume populated by Django `collectstatic` during the image build.
- The frontend is built with an empty `VITE_API_BASE_URL`, so it calls relative `/api/v1` through nginx.
- Backend health check calls `GET /api/health/`.

Stop the stack:

```bash
docker compose down
```

---

## API Documentation

Base API prefix:

```text
/api/v1/
```

### Documentation Endpoints

| Interface | URL |
|---|---|
| OpenAPI schema (JSON/YAML) | `/api/schema/` |
| Swagger UI | `/api/schema/swagger-ui/` |
| ReDoc | `/api/schema/redoc/` |
| Health check (public) | `/api/health/` |

Through Docker, use `http://localhost/api/schema/swagger-ui/`.

### Authentication

The API uses **JWT Bearer authentication** (`rest_framework_simplejwt`).

1. `POST /api/v1/auth/login/` with `{ "username": "...", "password": "..." }` → returns `access`, `refresh`, and `user`.
2. Send the access token on protected requests:

```http
Authorization: Bearer <ACCESS_TOKEN>
```

3. `POST /api/v1/auth/refresh/` with `{ "refresh": "<REFRESH_TOKEN>" }` to obtain a new access token.
4. `POST /api/v1/auth/logout/` with `{ "refresh": "<REFRESH_TOKEN>" }` to blacklist the refresh token.

### Main API Modules

| Module | Method & Endpoint |
|---|---|
| Login | `POST /api/v1/auth/login/` |
| Logout | `POST /api/v1/auth/logout/` |
| Token refresh | `POST /api/v1/auth/refresh/` |
| Current profile | `GET /api/v1/auth/me/`, `PATCH /api/v1/auth/me/` |
| User management (ADMIN) | `GET/POST /api/v1/auth/users/`, `GET/PATCH /api/v1/auth/users/{id}/` |
| Academic years | `GET/POST /api/v1/academic-years/`, `GET/PATCH/PUT/DELETE /api/v1/academic-years/{id}/` |
| Classes | `GET/POST /api/v1/classes/`, `.../{id}/` |
| Sections | `GET/POST /api/v1/sections/`, `.../{id}/` |
| Students | `GET/POST /api/v1/students/`, `.../{id}/` (supports `status`, `gender`, `search`, `academic_class`, `academic_year`) |
| Student enrollments | `GET/POST /api/v1/students/{id}/enrollments/` (`400` if section does not belong to class) |
| Student transfer | `POST /api/v1/students/{id}/transfer/` (preserves marks/results and enrollment history) |
| Student section history | `GET /api/v1/students/{id}/section-history/` (enrollment/transfer log with readable old/new class and section) |
| Student results | `GET /api/v1/students/{id}/results/` |
| Subjects | `GET/POST /api/v1/subjects/`, `.../{id}/` |
| Class subjects | `GET/POST /api/v1/class-subjects/`, `.../{id}/` |
| Examinations | `GET/POST /api/v1/examinations/`, `.../{id}/` |
| Examination subjects | `GET/POST /api/v1/examinations/{id}/subjects/`; `GET/POST /api/v1/examination-subjects/`; `DELETE /api/v1/examination-subjects/{id}/` (`400` if marks already exist for the subject) |
| Marks | `GET /api/v1/marks/`, `GET/PATCH/PUT/DELETE /api/v1/marks/{id}/` |
| Bulk mark entry | `POST /api/v1/marks/bulk-entry/` |
| Grace marks | `POST /api/v1/marks/{id}/grace/` |
| Mark correction | `POST /api/v1/marks/{id}/correct/` |
| Mark history | `GET /api/v1/marks/{id}/history/` |
| Grading schemes | `GET/POST /api/v1/grading-schemes/`, `.../{id}/` |
| Scheme versions | `GET/POST /api/v1/grading-schemes/{id}/versions/`; `GET/POST/PATCH /api/v1/grading-versions/` (PATCH accepts `passing_percentage` and `require_all_subjects_pass`) |
| Grade ranges | `GET/POST /api/v1/grading-versions/{id}/ranges/`; `GET/POST /api/v1/grade-ranges/` |
| Calculate result preview | `POST /api/v1/results/publications/calculate/` |
| Publish results | `POST /api/v1/results/publications/publish/` |
| Publications | `GET /api/v1/results/publications/`, `.../{id}/`; `DELETE /api/v1/results/publications/{id}/` (also deletes its saved student results) |
| Recalculate / republish | `POST /api/v1/results/publications/{id}/recalculate/` |
| Publication student results | `GET /api/v1/results/publications/{id}/student-results/` |
| Student results | `GET /api/v1/results/student-results/`, `.../{id}/` |
| Supplementary exams | `GET/POST /api/v1/supplementary-exams/`, `.../{id}/` |
| Supplementary attempts | `GET/POST /api/v1/supplementary-exams/{id}/attempts/`; `GET/POST /api/v1/supplementary-attempts/` |
| Audit logs | `GET /api/v1/audit-logs/`, `.../{id}/` |

List endpoints are paginated with a standard response shape:

```json
{
  "success": true,
  "count": 10,
  "next": null,
  "previous": null,
  "total_pages": 1,
  "current_page": 1,
  "results": []
}
```

Errors from DRF validation/permission exceptions use a consistent shape:

```json
{
  "success": false,
  "message": "Human-readable message",
  "errors": { "...": ["details"] },
  "status_code": 400
}
```

Useful list query parameters: `page`, `page_size` (max 200), `search`, `ordering`, and model-specific filters (e.g. `status`, `academic_class`, `academic_year`, `examination_subject__examination`).

---

## Frontend Modules

The React app is routed with protected routes (`ProtectedRoute`) and guest-only login (`GuestRoute`), with JWT tokens stored in `localStorage` and automatic token refresh on `401` in `services/api.ts`.

### Pages / Routes

| Route | Page |
|---|---|
| `/login` | Login (JWT authentication) |
| `/` | Dashboard with live counts and recent examinations |
| `/students` | Student list, search, register/edit (includes academic year, class, and section mapping dropdowns) |
| `/students/:id` | Student details, current class/section, enrollment history, section-change history/log |
| `/academics` | Academic years management |
| `/classes` | Classes and sections management |
| `/subjects` | Subjects and class–subject assignment |
| `/examinations` | Examinations list and creation |
| `/examinations/:id` | Examination details, add/remove subjects (removal blocked when marks exist) |
| `/marks` | Marks entry for an examination's enrolled students (marks capped at subject maximum) |
| `/grace` | Grace marks & corrections: apply grace, correct marks, view adjustments and mark history |
| `/grading` | Grading schemes, versions, grade ranges, and pass/fail criteria (passing percentage + require all subjects pass) |
| `/results` | Result calculation preview and publication |
| `/publications` | Published results list with view/delete actions; delete asks for confirmation |
| `/publications/:id` | Publication details, student results, recalculation (pre-selects current grading version and opens the new version after recalculation) |
| `/supplementary` | Supplementary examination linking |
| `/audit` | Audit logs with action filtering and old → new change details |
| `/users` | Users & Teachers management (admin-only) |
| `/settings` | User profile settings |

### Frontend Services

API modules live in `frontend/src/services/`:

`api.ts` (Axios instance + JWT interceptors), `authService.ts`, `academicsService.ts`, `studentService.ts`, `examService.ts`, `marksService.ts`, `gradingService.ts`, `resultService.ts`, `userService.ts`.

### UI Design Principles

- Responsive layout: on mobile/tablet the sidebar becomes an off-canvas drawer opened from a header menu button with a backdrop overlay; content has zero left offset until `lg` and full left margin (`lg:ml-64`) on desktop.
- Responsive tables are wrapped in horizontal scroll containers; headers, toolbars, modals, forms, dashboard cards, tabs, and pagination stack or wrap on small screens.
- Reusable components (`Modal`, `Pagination`, `Loader`, `EmptyState`, `ErrorMessage`).
- Form validation with React Hook Form + Zod where configured.
- Protected routes and loading/error/empty states.
- API-driven data — no mock API layer.

---

## Testing

### Backend Tests

The backend uses **pytest + pytest-django**. Tests live in `backend/tests/` and are configured via `backend/pytest.ini`.

```bash
cd backend
pytest
```

> When using a Neon pooled connection, test-database teardown can occasionally be slow because the pooler holds sessions. `pytest --reuse-db` is recommended for repeat runs. Tests create a separate `test_<dbname>` database.

Current tests (`backend/tests/test_api_workflow.py`):

- Login returns access/refresh tokens and safe user data.
- Invalid login returns the consistent error JSON shape.
- Profile `GET` and `PATCH /auth/me/`.
- Unauthenticated access is rejected with `401`.
- Admin user management (list/create/deactivate) and teacher `403`.
- Full workflow: create student → enroll → verify list/filter → create examination → add subject -> remove unused subject -> protected subject delete rejected -> add subject -> over-max mark rejected -> bulk mark entry → list marks by examination → calculate preview → publish → view student results → apply grace marks (verify original preserved, adjustment/reason/approver stored, invalid grace rejected) → recalculate as version 2 (90%) → post-publication correction (stored as `CORRECTION` adjustment relative to current marks) → recalculate as version 3 (92%) → mark history → pass/fail criteria PATCH (validated 0–100; overall threshold affects preview status) → publish blocked while awaiting recalculation → recalculation of older publication uses next free version and supersedes active versions → publication DELETE → audit logs reachable.
- Pass/fail criteria unit test: failed subject behavior with `require_all_subjects_pass` enabled/disabled and overall `passing_percentage` thresholds.
- Student transfer regression: newly created classes/sections appear in lookup endpoints; mismatched class/section is rejected; class/section transfer closes the old enrollment and creates a new one; existing exam marks remain untouched; personal profile edits preserve enrollment/marks; section-change history and audit logs record old/new names, actor, and effective date.

Additional manual/API scenarios worth covering as the project grows: absent/exempted calculations, supplementary attempts, transaction rollback, concurrent publication, and role-restricted operations.

### Frontend Checks

Configured scripts in `frontend/package.json`:

```bash
npm run typecheck   # tsc --noEmit
npm run build       # tsc --noEmit && vite build
npm run dev         # Vite dev server
npm run preview     # Preview production build
```

There is currently no dedicated frontend unit-test runner configured in `package.json`; `typecheck` and `build` are the configured verification commands.

### Quality Checklist

- [x] Backend migrations run successfully.
- [x] Database constraints are defined and applied.
- [x] Authentication enforced; admin-only user management enforced by backend.
- [x] Mark calculations covered by workflow tests.
- [x] Enrollment history preserved on transfer (service design).
- [x] Published results versioned and never silently overwritten.
- [x] Corrections and grace marks recorded as auditable adjustments/history.
- [x] Frontend production build succeeds.
- [x] Backend tests pass (`6 passed`).

---

## Security and Data Integrity

- JWT authentication with access/refresh tokens, rotation, and blacklist support.
- Admin-only user management; server-side validation for sensitive operations.
- Passwords stored using Django’s hashing; never returned by serializers.
- Validation on marks (range against maximum marks in both UI and API, grace/correction rules); examination subject removal is rejected if marks reference it.
- PostgreSQL relational constraints, UUID primary keys, check constraints.
- Transactional publication and enrollment operations (`transaction.atomic`).
- Historical preservation: `StudentEnrollment` records, `MarkHistory`, `MarkAdjustment`, versioned `ResultPublication`, `ResultSnapshot`.
- Audit logging service for important actions.
- Environment variables hold all secrets; `.env` is gitignored and excluded from Docker images via `.dockerignore`.
- Centralized exception handler for consistent API errors.
- CORS limited to configured origins in production (`CORS_ALLOW_ALL_ORIGINS` only when `DEBUG=True`).

---

## Deployment

The application is container-ready and can also be deployed using separate frontend, backend, and managed PostgreSQL hosting.

### Deployment Components

| Component | Requirement |
|---|---|
| Frontend | Static hosting (`frontend/dist`) or the provided nginx container |
| Backend | Python 3.12+ host (gunicorn) or the provided backend container |
| Database | Managed PostgreSQL (e.g. Neon) |
| Reverse Proxy | nginx (included in the Docker setup) |
| Environment | Production environment variables |

### Production Checklist

- Set `DEBUG=False`.
- Set a strong, unique `SECRET_KEY`.
- Configure `DATABASE_URL` with production PostgreSQL credentials.
- Configure `ALLOWED_HOSTS` for your domain(s).
- Configure `CORS_ALLOWED_ORIGINS` for your frontend origin(s).
- Set `VITE_API_BASE_URL` appropriately for the built frontend (or leave empty to use relative `/api/v1` behind nginx).
- Run `python manage.py migrate` (the backend container runs migrations on startup).
- Ensure `collectstatic` runs and static files are served (`/static/`).
- Verify `/api/health/` returns `{"status": "ok"}`.
- Verify JWT login and critical result-processing workflows.
- Change/remove seeded demo accounts.
- Confirm database backups and recovery procedures.
- Verify API documentation access if it should be public.

Do not use development credentials or debug settings in production.

---

## Future Enhancements

- Student and parent portals.
- Downloadable PDF report cards.
- Automated result notifications.
- Attendance management integration.
- Advanced analytics and performance dashboards.
- Export results to Excel and PDF.
- Multi-school / multi-institution support.
- Configurable examination templates.
- Additional reporting and audit tools.

---

## Author

**Sreejith S**

Full Stack Developer

- GitHub: [github.com/sreejithsajai01](https://github.com/sreejithsajai01)

---

## Project Status

This project is developed as a full-stack software engineering assessment project, demonstrating relational database design, REST API development, React frontend development, examination business logic, historical data management, and result-processing workflows.

**Core development priorities:** data integrity, accurate result calculations, secure permissions, and preservation of historical academic records.

*Built with Python, Django REST Framework, React, TypeScript, and PostgreSQL.*

PROJECT LINK "https://school-examination-system-omega.vercel.app/examinations"