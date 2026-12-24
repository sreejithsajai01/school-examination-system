"""URL patterns for the academics app."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AcademicYearViewSet, ClassViewSet, SectionViewSet

router = DefaultRouter()
router.register('academic-years', AcademicYearViewSet, basename='academic-year')
router.register('classes', ClassViewSet, basename='class')
router.register('sections', SectionViewSet, basename='section')

urlpatterns = [
    path('', include(router.urls)),
]
