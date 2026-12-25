"""ViewSets for the academics app."""
from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import AcademicYear, Class, Section
from apps.audit.mixins import AuditCRUDMixin
from .serializers import AcademicYearSerializer, ClassSerializer, SectionSerializer


class AcademicYearViewSet(AuditCRUDMixin, viewsets.ModelViewSet):
    audit_entity_type = 'AcademicYear'
    queryset = AcademicYear.objects.all()
    serializer_class = AcademicYearSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status']
    search_fields = ['name']
    ordering_fields = ['name', 'start_date', 'end_date']


class ClassViewSet(AuditCRUDMixin, viewsets.ModelViewSet):
    audit_entity_type = 'Class'
    queryset = Class.objects.all()
    serializer_class = ClassSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name']
    ordering_fields = ['name']


class SectionViewSet(AuditCRUDMixin, viewsets.ModelViewSet):
    audit_entity_type = 'Section'
    queryset = Section.objects.select_related('academic_class').all()
    serializer_class = SectionSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['academic_class']
    search_fields = ['name', 'academic_class__name']
    ordering_fields = ['name']
