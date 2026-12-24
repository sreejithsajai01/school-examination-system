"""Root URL configuration."""
from django.contrib import admin
from django.http import JsonResponse
from django.urls import path, include
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

api_v1_patterns = [
    path('auth/', include('apps.accounts.urls')),
    path('', include('apps.academics.urls')),
    path('', include('apps.students.urls')),
    path('', include('apps.subjects.urls')),
    path('', include('apps.examinations.urls')),
    path('', include('apps.marks.urls')),
    path('', include('apps.grading.urls')),
    path('', include('apps.results.urls')),
    path('', include('apps.supplementary.urls')),
    path('', include('apps.audit.urls')),
]

def health_check(request):
    """Unauthenticated liveness endpoint used by container health checks."""
    return JsonResponse({'status': 'ok'})


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/health/', health_check, name='health-check'),
    path('api/v1/', include(api_v1_patterns)),
    # OpenAPI schema
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/schema/swagger-ui/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/schema/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]
