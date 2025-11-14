from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import BasePermission

from organizations.models import Organization


class IsOrganizationOwner(BasePermission):
    def has_permission(self, request, view):
        organization_id = view.kwargs.get('organization_id')
        if not organization_id:
            return False

        try:
            organization = Organization.objects.get(id=organization_id)
        except Organization.DoesNotExist:
            raise PermissionDenied("Организация не найдена")

        if organization.owner_user != request.user:
            raise PermissionDenied("Вы не являетесь владельцем этой организации")

        return True
