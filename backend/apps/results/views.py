"""Result API views."""
from rest_framework import viewsets, status, filters, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from apps.audit.services import AuditService
from .models import ResultPublication, StudentResult, ResultSubjectDetail
from .serializers import (
    ResultPublicationSerializer, StudentResultSerializer, StudentResultListSerializer,
    ResultSubjectDetailSerializer, CalculatePreviewSerializer,
    PublishSerializer, RecalculateSerializer,
)
from .services import ResultPublicationService
from common.exceptions import ServiceError


class ResultPublicationViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    queryset = ResultPublication.objects.select_related(
        'examination', 'grading_version__grading_scheme', 'published_by'
    ).all()
    serializer_class = ResultPublicationSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['examination', 'publication_status']
    ordering_fields = ['created_at', 'version_number']

    def destroy(self, request, *args, **kwargs):
        publication = self.get_object()
        old_data = AuditService.snapshot(
            publication,
            fields=[
                'id', 'examination', 'grading_version', 'version_number',
                'publication_status', 'published_by', 'published_at',
            ],
        )
        old_data['student_count'] = publication.student_results.count()
        entity_id = str(publication.id)
        publication.delete()
        AuditService.log_safe(
            user=request.user,
            action='DELETE',
            entity_type='ResultPublication',
            entity_id=entity_id,
            old_data=old_data,
            request=request,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=False, methods=['post'], url_path='calculate')
    def calculate(self, request):
        serializer = CalculatePreviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            preview = ResultPublicationService.calculate_preview(
                examination_id=str(serializer.validated_data['examination_id']),
                grading_version_id=str(serializer.validated_data['grading_version_id']),
            )
        except ServiceError as e:
            return Response({'detail': e.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'results': preview})

    @action(detail=False, methods=['post'], url_path='publish')
    def publish(self, request):
        serializer = PublishSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            publication = ResultPublicationService.publish(
                examination_id=str(serializer.validated_data['examination_id']),
                grading_version_id=str(serializer.validated_data['grading_version_id']),
                published_by=request.user,
            )
        except ServiceError as e:
            return Response({'detail': e.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            ResultPublicationSerializer(publication).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=['post'], url_path='recalculate')
    def recalculate(self, request, pk=None):
        serializer = RecalculateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            publication = ResultPublicationService.recalculate_and_publish(
                publication_id=pk,
                grading_version_id=str(serializer.validated_data['grading_version_id']),
                published_by=request.user,
            )
        except ServiceError as e:
            return Response({'detail': e.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(ResultPublicationSerializer(publication).data)

    @action(detail=True, methods=['get'], url_path='student-results')
    def student_results(self, request, pk=None):
        publication = self.get_object()
        qs = StudentResult.objects.filter(
            result_publication=publication
        ).select_related('student')
        return Response(StudentResultListSerializer(qs, many=True).data)


class StudentResultViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = StudentResult.objects.select_related(
        'student', 'result_publication__examination'
    ).prefetch_related('subject_details__subject').all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['result_publication', 'student', 'result_status']
    search_fields = ['student__first_name', 'student__last_name', 'student__admission_number']

    def get_serializer_class(self):
        if self.action == 'list':
            return StudentResultListSerializer
        return StudentResultSerializer
