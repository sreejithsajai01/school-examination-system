from django.db.models import ProtectedError
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Examination, ExaminationSubject
from .serializers import (
    ExaminationSerializer, ExaminationListSerializer, ExaminationSubjectSerializer
)


class ExaminationViewSet(viewsets.ModelViewSet):
    queryset = Examination.objects.select_related('academic_year', 'academic_class').all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'examination_type', 'academic_year', 'academic_class']
    search_fields = ['name']
    ordering_fields = ['name', 'start_date', 'created_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return ExaminationListSerializer
        return ExaminationSerializer

    @action(detail=True, methods=['get', 'post'], url_path='subjects')
    def subjects(self, request, pk=None):
        examination = self.get_object()
        if request.method == 'GET':
            qs = ExaminationSubject.objects.filter(
                examination=examination
            ).select_related('subject')
            return Response(ExaminationSubjectSerializer(qs, many=True).data)
        # POST
        data = request.data.copy()
        data['examination'] = str(examination.id)
        serializer = ExaminationSubjectSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ExaminationSubjectViewSet(viewsets.ModelViewSet):
    queryset = ExaminationSubject.objects.select_related('examination', 'subject').all()
    serializer_class = ExaminationSubjectSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['examination', 'subject']

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            instance.delete()
        except ProtectedError:
            return Response(
                {
                    'detail': (
                        'Cannot remove this subject because marks have already been '
                        'entered for it. Remove the related marks first.'
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)
