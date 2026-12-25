from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Subject, ClassSubject
from apps.audit.mixins import AuditCRUDMixin
from .serializers import SubjectSerializer, ClassSubjectSerializer


class SubjectViewSet(AuditCRUDMixin, viewsets.ModelViewSet):
    audit_entity_type = 'Subject'
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'subject_code']
    ordering_fields = ['name', 'subject_code']


class ClassSubjectViewSet(AuditCRUDMixin, viewsets.ModelViewSet):
    audit_entity_type = 'ClassSubject'
    queryset = ClassSubject.objects.select_related('academic_class', 'subject').all()
    serializer_class = ClassSubjectSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['academic_class', 'subject']
    search_fields = ['subject__name', 'academic_class__name']
