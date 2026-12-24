from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SupplementaryExamViewSet, SupplementaryAttemptViewSet

router = DefaultRouter()
router.register('supplementary-exams', SupplementaryExamViewSet, basename='supplementary-exam')
router.register('supplementary-attempts', SupplementaryAttemptViewSet, basename='supplementary-attempt')

urlpatterns = [path('', include(router.urls))]
