"""ViewSets for students app."""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Student, StudentEnrollment
from .serializers import (
    StudentSerializer, StudentListSerializer,
    StudentEnrollmentSerializer, TransferStudentSerializer,
)
from .services import EnrollmentService
from apps.academics.models import AcademicYear, Class, Section
from common.exceptions import ServiceError


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.prefetch_related('enrollments').all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'gender']
    search_fields = ['first_name', 'last_name', 'admission_number']
    ordering_fields = ['last_name', 'first_name', 'admission_number', 'created_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return StudentListSerializer
        return StudentSerializer

    @action(detail=True, methods=['get', 'post'], url_path='enrollments')
    def enrollments(self, request, pk=None):
        student = self.get_object()
        if request.method == 'GET':
            qs = StudentEnrollment.objects.filter(student=student).select_related(
                'academic_year', 'academic_class', 'section'
            )
            return Response(StudentEnrollmentSerializer(qs, many=True).data)

        # POST — create new enrollment
        serializer = StudentEnrollmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            enrollment = EnrollmentService.enroll_student(
                student=student,
                academic_year=data['academic_year'],
                academic_class=data['academic_class'],
                section=data['section'],
                start_date=data['start_date'],
                enrolled_by=request.user,
            )
        except ServiceError as e:
            return Response({'detail': e.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            StudentEnrollmentSerializer(enrollment).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=['post'], url_path='transfer')
    def transfer(self, request, pk=None):
        student = self.get_object()
        serializer = TransferStudentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            new_class = Class.objects.get(id=data['new_class'])
            new_section = Section.objects.get(id=data['new_section'])
            academic_year = AcademicYear.objects.get(id=data['academic_year'])
            enrollment = EnrollmentService.transfer_student(
                student=student,
                new_class=new_class,
                new_section=new_section,
                academic_year=academic_year,
                transfer_date=data['transfer_date'],
                transferred_by=request.user,
            )
        except (Class.DoesNotExist, Section.DoesNotExist, AcademicYear.DoesNotExist) as e:
            return Response({'detail': str(e)}, status=status.HTTP_404_NOT_FOUND)
        except ServiceError as e:
            return Response({'detail': e.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(StudentEnrollmentSerializer(enrollment).data)

    @action(detail=True, methods=['get'], url_path='results')
    def results(self, request, pk=None):
        student = self.get_object()
        from apps.results.models import StudentResult
        from apps.results.serializers import StudentResultSerializer
        results = StudentResult.objects.filter(
            student=student
        ).select_related('result_publication__examination')
        return Response(StudentResultSerializer(results, many=True).data)
