from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import GradingScheme, GradingVersion, GradeRange
from .serializers import GradingSchemeSerializer, GradingVersionSerializer, GradeRangeSerializer


class GradingSchemeViewSet(viewsets.ModelViewSet):
    queryset = GradingScheme.objects.prefetch_related('versions__grade_ranges').all()
    serializer_class = GradingSchemeSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['academic_year']
    search_fields = ['name']

    @action(detail=True, methods=['get', 'post'], url_path='versions')
    def versions(self, request, pk=None):
        scheme = self.get_object()
        if request.method == 'GET':
            qs = GradingVersion.objects.filter(grading_scheme=scheme).prefetch_related('grade_ranges')
            return Response(GradingVersionSerializer(qs, many=True).data)
        data = request.data.copy()
        data['grading_scheme'] = str(scheme.id)
        # Auto-increment version_number
        last = GradingVersion.objects.filter(grading_scheme=scheme).order_by('-version_number').first()
        data.setdefault('version_number', (last.version_number + 1) if last else 1)
        serializer = GradingVersionSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class GradingVersionViewSet(viewsets.ModelViewSet):
    queryset = GradingVersion.objects.prefetch_related('grade_ranges').all()
    serializer_class = GradingVersionSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['grading_scheme', 'status']

    @action(detail=True, methods=['get', 'post'], url_path='ranges')
    def ranges(self, request, pk=None):
        version = self.get_object()
        if request.method == 'GET':
            qs = GradeRange.objects.filter(grading_version=version)
            return Response(GradeRangeSerializer(qs, many=True).data)
        data = request.data.copy()
        data['grading_version'] = str(version.id)
        serializer = GradeRangeSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class GradeRangeViewSet(viewsets.ModelViewSet):
    queryset = GradeRange.objects.all()
    serializer_class = GradeRangeSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['grading_version']
