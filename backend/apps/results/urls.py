from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ResultPublicationViewSet, StudentResultViewSet

router = DefaultRouter()
router.register('results/publications', ResultPublicationViewSet, basename='result-publication')
router.register('results/student-results', StudentResultViewSet, basename='student-result')

urlpatterns = [path('', include(router.urls))]
