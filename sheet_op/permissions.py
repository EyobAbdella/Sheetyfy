from rest_framework.permissions import BasePermission
from .models import Sheet


class SheetAuthorizationPermission(BasePermission):

    def has_permission(self, request, view):
        uuid = view.kwargs.get("uuid")
        try:
            sheet = Sheet.objects.get(id=uuid)
        except Sheet.DoesNotExist:
            return False

        auth_header = request.headers.get("Authorization")

        if sheet.auth_type == Sheet.AUTH_TYPE_NONE:
            return True

        if not auth_header:
            return False

        if sheet.auth_type == Sheet.AUTH_TYPE_BASIC:
            return auth_header == f"{Sheet.AUTH_TYPE_BASIC} {sheet.authorization}"

        if sheet.auth_type == Sheet.AUTH_TYPE_BEARER:
            return auth_header == f"{Sheet.AUTH_TYPE_BEARER} {sheet.authorization}"

        return False
