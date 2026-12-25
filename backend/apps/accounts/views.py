"""Authentication and account views."""
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView as BaseTokenRefreshView
from drf_spectacular.utils import extend_schema
from .serializers import LoginSerializer, UserSerializer, UserCreateSerializer
from .models import User
from apps.audit.services import AuditService
from common.permissions import IsAdmin

USER_AUDIT_FIELDS = [
    'id', 'username', 'email', 'first_name', 'last_name',
    'role', 'is_active', 'is_staff',
]


class LoginView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(request=LoginSerializer, responses={200: None})
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': UserSerializer(user).data,
        })


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
        except Exception:
            pass
        return Response({'message': 'Logged out successfully.'})


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        old_data = AuditService.snapshot(request.user, USER_AUDIT_FIELDS)
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        AuditService.log_safe(
            user=request.user,
            action='UPDATE',
            entity_type='User',
            entity_id=str(request.user.pk),
            old_data=old_data,
            new_data=AuditService.snapshot(request.user, USER_AUDIT_FIELDS),
            request=request,
        )
        return Response(serializer.data)


class TokenRefreshView(BaseTokenRefreshView):
    pass


class UserListView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        users = User.objects.all()
        return Response(UserSerializer(users, many=True).data)

    def post(self, request):
        serializer = UserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        AuditService.log_safe(
            user=request.user,
            action='CREATE',
            entity_type='User',
            entity_id=str(user.pk),
            new_data=AuditService.snapshot(user, USER_AUDIT_FIELDS),
            request=request,
        )
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class UserDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def _get_user(self, pk):
        try:
            return User.objects.get(pk=pk)
        except User.DoesNotExist:
            return None

    def get(self, request, pk):
        user = self._get_user(pk)
        if not user:
            return Response({'detail': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(UserSerializer(user).data)

    def patch(self, request, pk):
        user = self._get_user(pk)
        if not user:
            return Response({'detail': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)
        if user.pk == request.user.pk and request.data.get('is_active') is False:
            return Response(
                {'detail': 'You cannot deactivate your own account.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        old_data = AuditService.snapshot(user, USER_AUDIT_FIELDS)
        serializer = UserSerializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        AuditService.log_safe(
            user=request.user,
            action='UPDATE',
            entity_type='User',
            entity_id=str(user.pk),
            old_data=old_data,
            new_data=AuditService.snapshot(user, USER_AUDIT_FIELDS),
            request=request,
        )
        return Response(serializer.data)
