"""Management command to seed demo data."""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
import random


class Command(BaseCommand):
    help = 'Seeds the database with demo data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Seeding data...')
        self._create_users()
        academic_year = self._create_academics()
        classes, sections = self._create_classes_sections()
        subjects = self._create_subjects(classes)
        students = self._create_students(academic_year, classes, sections)
        self._create_examination(academic_year, classes[0], subjects)
        self.stdout.write(self.style.SUCCESS('Seed data created successfully!'))

    def _create_users(self):
        from apps.accounts.models import User
        from common.constants import UserRole

        for username, password, role in [
            ('admin', 'admin123', UserRole.ADMIN),
            ('teacher', 'teacher123', UserRole.TEACHER),
            ('examcontroller', 'exam123', UserRole.EXAM_CONTROLLER),
            ('principal', 'principal123', UserRole.PRINCIPAL),
        ]:
            if not User.objects.filter(username=username).exists():
                User.objects.create_user(
                    username=username,
                    email=f'{username}@school.com',
                    password=password,
                    role=role,
                    first_name=username.capitalize(),
                    is_staff=(role == UserRole.ADMIN),
                    is_superuser=(role == UserRole.ADMIN),
                )
                self.stdout.write(f'  Created user: {username}')

    def _create_academics(self):
        from apps.academics.models import AcademicYear
        from common.constants import AcademicYearStatus

        ay, created = AcademicYear.objects.get_or_create(
            name='2024-2025',
            defaults={
                'start_date': date(2024, 4, 1),
                'end_date': date(2025, 3, 31),
                'status': AcademicYearStatus.ACTIVE,
            }
        )
        if created:
            self.stdout.write('  Created academic year: 2024-2025')
        return ay

    def _create_classes_sections(self):
        from apps.academics.models import Class, Section

        classes = []
        all_sections = []
        for class_name in ['Grade 8', 'Grade 9', 'Grade 10']:
            cls, _ = Class.objects.get_or_create(name=class_name)
            classes.append(cls)
            for section_name in ['A', 'B']:
                sec, _ = Section.objects.get_or_create(
                    academic_class=cls, name=section_name
                )
                all_sections.append(sec)

        self.stdout.write(f'  Created {len(classes)} classes, {len(all_sections)} sections')
        return classes, all_sections

    def _create_subjects(self, classes):
        from apps.subjects.models import Subject, ClassSubject

        subject_data = [
            ('Mathematics', 'MATH001'),
            ('Science', 'SCI001'),
            ('English', 'ENG001'),
            ('History', 'HIST001'),
            ('Computer Science', 'CS001'),
        ]
        subjects = []
        for name, code in subject_data:
            subj, _ = Subject.objects.get_or_create(
                subject_code=code,
                defaults={'name': name}
            )
            subjects.append(subj)
            for cls in classes:
                ClassSubject.objects.get_or_create(academic_class=cls, subject=subj)

        self.stdout.write(f'  Created {len(subjects)} subjects')
        return subjects

    def _create_students(self, academic_year, classes, sections):
        from apps.students.models import Student, StudentEnrollment
        from common.constants import StudentStatus, EnrollmentStatus, GenderChoices

        students = []
        genders = [GenderChoices.MALE, GenderChoices.FEMALE]
        first_names = ['Amir', 'Fatima', 'David', 'Sarah', 'Chen', 'Maya', 'Omar', 'Priya', 'James', 'Zara']
        last_names = ['Khan', 'Ali', 'Smith', 'Johnson', 'Zhang', 'Patel', 'Brown', 'Garcia', 'Wilson', 'Ahmed']

        cls = classes[0]  # Grade 8
        section_a = sections[0]  # Grade 8 A

        for i in range(10):
            adm_no = f'2024{str(i+1).zfill(4)}'
            student, created = Student.objects.get_or_create(
                admission_number=adm_no,
                defaults={
                    'first_name': first_names[i],
                    'last_name': last_names[i],
                    'date_of_birth': date(2010, random.randint(1, 12), random.randint(1, 28)),
                    'gender': genders[i % 2],
                    'guardian_name': f'{last_names[i]} Senior',
                    'guardian_contact': f'0700{random.randint(100000, 999999)}',
                    'status': StudentStatus.ACTIVE,
                }
            )
            if created:
                StudentEnrollment.objects.get_or_create(
                    student=student,
                    academic_year=academic_year,
                    enrollment_status=EnrollmentStatus.ACTIVE,
                    defaults={
                        'academic_class': cls,
                        'section': section_a,
                        'start_date': date(2024, 4, 1),
                    }
                )
            students.append(student)

        self.stdout.write(f'  Created {len(students)} students')
        return students

    def _create_examination(self, academic_year, academic_class, subjects):
        from apps.examinations.models import Examination, ExaminationSubject
        from common.constants import ExaminationType, ExaminationStatus

        exam, created = Examination.objects.get_or_create(
            name='First Unit Test 2024',
            academic_year=academic_year,
            academic_class=academic_class,
            defaults={
                'examination_type': ExaminationType.UNIT_TEST,
                'start_date': date(2024, 6, 10),
                'end_date': date(2024, 6, 20),
                'status': ExaminationStatus.COMPLETED,
            }
        )

        if created:
            for i, subject in enumerate(subjects):
                ExaminationSubject.objects.get_or_create(
                    examination=exam,
                    subject=subject,
                    defaults={
                        'maximum_marks': 100,
                        'passing_marks': 35,
                        'examination_date': date(2024, 6, 10 + i),
                    }
                )
            self.stdout.write(f'  Created examination: {exam.name}')

        # Create a default grading scheme
        self._create_grading_scheme(academic_year)

    def _create_grading_scheme(self, academic_year):
        from apps.grading.models import GradingScheme, GradingVersion, GradeRange
        from common.constants import GradingVersionStatus

        scheme, _ = GradingScheme.objects.get_or_create(
            name='Standard Grading',
            defaults={'academic_year': academic_year, 'description': 'Default grading scheme'}
        )
        version, created = GradingVersion.objects.get_or_create(
            grading_scheme=scheme,
            version_number=1,
            defaults={'status': GradingVersionStatus.ACTIVE}
        )
        if created:
            grade_ranges = [
                ('A+', 90, 100, 4.0),
                ('A',  80, 89,  4.0),
                ('B+', 70, 79,  3.5),
                ('B',  60, 69,  3.0),
                ('C+', 50, 59,  2.5),
                ('C',  40, 49,  2.0),
                ('D',  35, 39,  1.0),
                ('F',  0,  34,  0.0),
            ]
            for grade, min_pct, max_pct, points in grade_ranges:
                GradeRange.objects.get_or_create(
                    grading_version=version,
                    grade=grade,
                    defaults={
                        'minimum_percentage': min_pct,
                        'maximum_percentage': max_pct,
                        'grade_points': points,
                    }
                )
            self.stdout.write('  Created grading scheme: Standard Grading')
