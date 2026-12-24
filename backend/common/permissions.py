"""Role-based permission classes."""
from rest_framework.permissions import BasePermission
from common.constants import UserRole


class IsAdmin(BasePermission):
    """Allow access only to users with ADMIN role."""

    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.role == UserRole.ADMIN
        )


class IsTeacher(BasePermission):
    """Allow access only to users with TEACHER role."""

    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.role == UserRole.TEACHER
        )


class IsExamController(BasePermission):
    """Allow access only to users with EXAM_CONTROLLER role."""

    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.role == UserRole.EXAM_CONTROLLER
        )


class IsPrincipal(BasePermission):
    """Allow access only to users with PRINCIPAL role."""

    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.role == UserRole.PRINCIPAL
        )


class IsAdminOrExamController(BasePermission):
    """Allow ADMIN or EXAM_CONTROLLER."""

    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.role in (UserRole.ADMIN, UserRole.EXAM_CONTROLLER)
        )


class IsAdminOrTeacher(BasePermission):
    """Allow ADMIN or TEACHER."""

    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.role in (UserRole.ADMIN, UserRole.TEACHER)
        )


class IsStaffMember(BasePermission):
    """Allow any authenticated staff (any role)."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)
