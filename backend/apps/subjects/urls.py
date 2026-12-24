from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SubjectViewSet, ClassSubjectViewSet

router = DefaultRouter()
router.register('subjects', SubjectViewSet, basename='subject')
router.register('class-subjects', ClassSubjectViewSet, basename='class-subject')

urlpatterns = [path('', include(router.urls))]
