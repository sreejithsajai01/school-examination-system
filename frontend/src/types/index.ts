// ─── Auth ─────────────────────────────────────────────────────────────────
export interface User {
  id: string
  username: string
  email: string
  first_name: string
  last_name: string
  full_name: string
  role: 'ADMIN' | 'TEACHER' | 'EXAM_CONTROLLER' | 'PRINCIPAL'
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface LoginPayload { username: string; password: string }
export interface AuthTokens { access: string; refresh: string; user: User }

// ─── Academics ────────────────────────────────────────────────────────────
export interface AcademicYear {
  id: string; name: string; start_date: string; end_date: string
  status: 'ACTIVE' | 'INACTIVE' | 'ARCHIVED'; created_at: string
}
export interface Class { id: string; name: string; created_at: string }
export interface Section {
  id: string; academic_class: string; name: string
  academic_class_name?: string; created_at: string
}

// ─── Subjects ─────────────────────────────────────────────────────────────
export interface Subject {
  id: string; name: string; subject_code: string; description: string
}
export interface ClassSubject {
  id: string; academic_class: string; subject: string
  class_name?: string; subject_name?: string
}

// ─── Students ─────────────────────────────────────────────────────────────
export interface Student {
  id: string; admission_number: string; first_name: string; last_name: string
  full_name: string; date_of_birth: string
  gender: 'MALE' | 'FEMALE' | 'OTHER'
  guardian_name: string; guardian_contact: string
  status: 'ACTIVE' | 'INACTIVE' | 'TRANSFERRED'
  current_enrollment?: StudentEnrollment | null
  created_at: string; updated_at: string
}
export interface StudentEnrollment {
  id: string; student: string; academic_year: string; academic_year_name: string
  academic_class: string; class_name: string; section: string; section_name: string
  start_date: string; end_date: string | null
  enrollment_status: 'ACTIVE' | 'CLOSED' | 'TRANSFERRED'; created_at: string
}
export interface SectionChangeLog {
  id: string; action: string; changed_at: string; changed_by: string | null
  effective_date: string | null
  from_academic_year: string | null; from_class: string | null; from_section: string | null
  to_academic_year: string | null; to_class: string | null; to_section: string | null
  reason: string
}

// ─── Examinations ─────────────────────────────────────────────────────────
export interface Examination {
  id: string; name: string; academic_year: string; academic_class: string
  examination_type: string; start_date: string; end_date: string
  status: 'DRAFT' | 'SCHEDULED' | 'ONGOING' | 'COMPLETED' | 'PUBLISHED'
  created_at: string; updated_at: string
}
export interface ExaminationSubject {
  id: string; examination: string; subject: string; subject_name?: string
  maximum_marks: string; passing_marks: string; examination_date: string | null
}

// ─── Marks ────────────────────────────────────────────────────────────────
export interface Mark {
  id: string; examination_subject: string; student: string
  student_name: string; subject_name: string; maximum_marks: string
  original_marks: string | null
  attendance_status: 'PRESENT' | 'ABSENT' | 'EXEMPTED'
  attempt_number: number; created_at: string; updated_at: string
  adjustments: MarkAdjustment[]
}
export interface MarkAdjustment {
  id: string; mark: string; adjustment_type: 'GRACE' | 'CORRECTION'
  adjustment_marks: string; reason: string; approved_by: string | null
  approved_by_username: string | null; created_at: string
}
export interface MarkHistory {
  id: string; mark: string; previous_marks: string | null; updated_marks: string | null
  previous_attendance: string; updated_attendance: string
  reason: string; changed_by: string | null; changed_by_username: string | null
  created_at: string
}

// ─── Grading ──────────────────────────────────────────────────────────────
export interface GradingScheme {
  id: string; name: string; academic_year: string | null; description: string; created_at: string
}
export interface GradingVersion {
  id: string; grading_scheme: string; version_number: number
  status: 'DRAFT' | 'ACTIVE' | 'ARCHIVED'
  passing_percentage: string; require_all_subjects_pass: boolean
  created_at: string
}
export interface GradeRange {
  id: string; grading_version: string; minimum_percentage: string
  maximum_percentage: string; grade: string; grade_points: string | null; description: string
}

// ─── Results ──────────────────────────────────────────────────────────────
export interface ResultPublication {
  id: string; examination: string; examination_name: string
  grading_version: string; grading_version_name: string; version_number: number
  publication_status: 'DRAFT' | 'PUBLISHED' | 'SUPERSEDED' | 'REQUIRES_RECALCULATION'
  published_by: string | null; published_by_username: string | null
  published_at: string | null; student_count: number; created_at: string
}
export interface StudentResult {
  id: string; result_publication: string; examination_name: string
  student: string; student_name: string; admission_number: string
  total_marks: string; maximum_marks: string; percentage: string
  overall_grade: string; result_status: 'PASS' | 'FAIL' | 'ABSENT' | 'INCOMPLETE'
  subject_details: ResultSubjectDetail[]; created_at: string
}
export interface ResultSubjectDetail {
  id: string; subject: string; subject_name: string; subject_code: string
  examination_subject: string | null; original_marks: string | null
  adjustment_marks: string; obtained_marks: string | null
  maximum_marks: string; percentage: string | null; grade: string
  attendance_status: 'PRESENT' | 'ABSENT' | 'EXEMPTED'
}

// ─── Supplementary ────────────────────────────────────────────────────────
export interface SupplementaryExam {
  id: string; original_examination: string; supplementary_examination: string; created_at: string
}

// ─── Audit ────────────────────────────────────────────────────────────────
export interface AuditLog {
  id: string; user: string | null; username: string | null; action: string; entity_type: string
  entity_id: string; old_data: Record<string, unknown> | null
  new_data: Record<string, unknown> | null; reason: string
  ip_address: string | null; created_at: string
}

// ─── API Pagination ───────────────────────────────────────────────────────
export interface PaginatedResponse<T> {
  count: number; next: string | null; previous: string | null; results: T[]
}
