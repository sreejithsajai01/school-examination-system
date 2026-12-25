from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Mark, MarkHistory
from apps.audit.mixins import AuditCRUDMixin
from .serializers import (
    MarkSerializer, BulkMarkEntrySerializer, GraceMarkSerializer,
    MarkCorrectionSerializer, MarkHistorySerializer,
)
from .services import MarksService
from common.exceptions import ServiceError


class MarkViewSet(AuditCRUDMixin, viewsets.ModelViewSet):
    audit_entity_type = 'Mark'
    audit_fields = [
        'id', 'examination_subject', 'student', 'original_marks',
        'attendance_status', 'attempt_number',
    ]
    queryset = Mark.objects.select_related(
        'examination_subject__subject',
        'examination_subject__examination',
        'student',
    ).prefetch_related('adjustments').all()
    serializer_class = MarkSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = [
        'examination_subject', 'student',
        'attendance_status', 'attempt_number',
        'examination_subject__examination',
    ]
    search_fields = ['student__first_name', 'student__last_name', 'student__admission_number']
    ordering_fields = ['created_at', 'updated_at']

    @action(detail=False, methods=['post'], url_path='bulk-entry')
    def bulk_entry(self, request):
        serializer = BulkMarkEntrySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            marks = MarksService.bulk_enter_marks(
                serializer.validated_data['marks'],
                entered_by=request.user,
            )
        except ServiceError as e:
            return Response({'detail': e.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            MarkSerializer(marks, many=True).data,
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=['post'], url_path='grace')
    def grace(self, request, pk=None):
        serializer = GraceMarkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            mark = MarksService.apply_grace(
                mark_id=pk,
                grace_marks=serializer.validated_data['grace_marks'],
                reason=serializer.validated_data['reason'],
                approved_by=request.user,
            )
        except ServiceError as e:
            return Response({'detail': e.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(MarkSerializer(mark).data)

    @action(detail=True, methods=['post'], url_path='correct')
    def correct(self, request, pk=None):
        serializer = MarkCorrectionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            mark = MarksService.correct_mark(
                mark_id=pk,
                new_marks=serializer.validated_data['new_marks'],
                reason=serializer.validated_data['reason'],
                corrected_by=request.user,
            )
        except ServiceError as e:
            return Response({'detail': e.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(MarkSerializer(mark).data)

    @action(detail=True, methods=['get'], url_path='history')
    def history(self, request, pk=None):
        mark = self.get_object()
        qs = MarkHistory.objects.filter(mark=mark).select_related('changed_by')
        return Response(MarkHistorySerializer(qs, many=True).data)
