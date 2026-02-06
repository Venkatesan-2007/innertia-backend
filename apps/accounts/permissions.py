from rest_framework.permissions import BasePermission


class IsStudent(BasePermission):
    message = "Only students can access this resource."

    def has_permission(self, request, view):
        return request.user and request.user.role == 'STUDENT'


class IsFaculty(BasePermission):
    message = "Only faculty members can access this resource."

    def has_permission(self, request, view):
        return request.user and request.user.role in ['FACULTY', 'SUPER_ADMIN']


class IsAdmin(BasePermission):
    message = "Only administrators can access this resource."

    def has_permission(self, request, view):
        return request.user and request.user.role in ['SUPER_ADMIN', 'COLLEGE_ADMIN']


class IsSuperAdmin(BasePermission):
    message = "Only super administrators can access this resource."

    def has_permission(self, request, view):
        return request.user and request.user.role == 'SUPER_ADMIN'


class IsCollegeAdmin(BasePermission):
    message = "Only college administrators can access this resource."

    def has_permission(self, request, view):
        return request.user and request.user.role == 'COLLEGE_ADMIN'


class IsAuthenticated(BasePermission):
    message = "Authentication is required."

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
