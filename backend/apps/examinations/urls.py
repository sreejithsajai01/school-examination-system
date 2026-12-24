from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ExaminationViewSet, ExaminationSubjectViewSet

router = DefaultRouter()
router.register('examinations', ExaminationViewSet, basename='examination')
router.register('examination-subjects', ExaminationSubjectViewSet, basename='examination-subject')

# Extra explicit route so frontend can POST to /examinations/{id}/exam-subjects/
urlpatterns = [path('', include(router.urls))]
