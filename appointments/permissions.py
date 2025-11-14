from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import BasePermission

from users.models import DoctorProfile


class IsDoctorOrOrganizationOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        user = request.user

        try:
            doctor_profile = DoctorProfile.objects.get(user=user)
            if obj.doctor == doctor_profile:
                return True
        except DoctorProfile.DoesNotExist:
            pass

        if obj.doctor.organization.owner_user == user:
            return True

        raise PermissionDenied("У вас нет прав для отмены этой записи")
