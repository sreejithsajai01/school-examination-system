from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import SupplementaryExam, SupplementaryAttempt
from apps.audit.mixins import AuditCRUDMixin
from apps.audit.services import AuditService
from .serializers import SupplementaryExamSerializer, SupplementaryAttemptSerializer


class SupplementaryExamViewSet(AuditCRUDMixin, viewsets.ModelViewSet):
    audit_entity_type = 'SupplementaryExam'
    queryset = SupplementaryExam.objects.select_related(
        'original_examination', 'supplementary_examination'
    ).all()
    serializer_class = SupplementaryExamSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['original_examination']

    @action(detail=True, methods=['get', 'post'], url_path='attempts')
    def attempts(self, request, pk=None):
        supp_exam = self.get_object()
        if request.method == 'GET':
            qs = SupplementaryAttempt.objects.filter(
                examination_subject__examination=supp_exam.supplementary_examination
            ).select_related('student', 'examination_subject__subject')
            return Response(SupplementaryAttemptSerializer(qs, many=True).data)
        serializer = SupplementaryAttemptSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        attempt = serializer.save()
        AuditService.log_safe(
            user=request.user,
            action='CREATE',
            entity_type='SupplementaryAttempt',
            entity_id=str(attempt.id),
            new_data=AuditService.snapshot(attempt),
            request=request,
        )
        return Response(
            SupplementaryAttemptSerializer(attempt).data,
            status=status.HTTP_201_CREATED,
        )


class SupplementaryAttemptViewSet(AuditCRUDMixin, viewsets.ModelViewSet):
    audit_entity_type = 'SupplementaryAttempt'
    queryset = SupplementaryAttempt.objects.select_related(
        'student', 'examination_subject__subject'
    ).all()
    serializer_class = SupplementaryAttemptSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['student', 'attempt_status', 'examination_subject']
