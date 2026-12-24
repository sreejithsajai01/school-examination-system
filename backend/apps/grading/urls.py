from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import GradingSchemeViewSet, GradingVersionViewSet, GradeRangeViewSet

router = DefaultRouter()
router.register('grading-schemes', GradingSchemeViewSet, basename='grading-scheme')
router.register('grading-versions', GradingVersionViewSet, basename='grading-version')
router.register('grade-ranges', GradeRangeViewSet, basename='grade-range')

urlpatterns = [path('', include(router.urls))]
