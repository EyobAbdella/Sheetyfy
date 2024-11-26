from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from sheet_op.utils import get_sheet_metadata
from .models import Sheet, TemplateSheet
import base64
import re


class SheetURLSerializer(serializers.Serializer):
    sheet_url = serializers.URLField()

    def validate_sheet_url(self, value):
        sheet_pattern = (
            r"https:\/\/docs\.google\.com\/spreadsheets\/d\/([a-zA-Z0-9_-]+)"
        )

        match = re.match(sheet_pattern, value)
        if not match:
            raise serializers.ValidationError("Invalid Google Sheet URL format.")

        self.sheet_id = match.group(1)
        return value

    def get_sheet_id(self):
        return getattr(self, "sheet_id", None)


class CreateSheetSerializer(serializers.ModelSerializer):
    is_template = serializers.SerializerMethodField()
    sheet_titles = serializers.SerializerMethodField()

    class Meta:
        model = Sheet
        fields = [
            "id",
            "user",
            "project_name",
            "sheet_id",
            "is_template",
            "sheet_titles",
            "enabled_methods",
        ]

    def get_is_template(self, obj):
        return hasattr(obj, "template")

    def get_sheet_titles(self, obj):
        user = self.context.get("user")

        if isinstance(obj, dict):
            sheet_id = obj.get("sheet_id") or self.context.get("sheet_id")
        else:
            sheet_id = obj.sheet_id or self.context.get("sheet_id")

        if not user or not sheet_id:
            return None
        return get_sheet_metadata(user, sheet_id)[0]

    def update(self, instance, validated_data):
        project_name = validated_data.get("project_name")
        if project_name:
            instance.project_name = project_name
            instance.save()
        return instance


class BasicAuthSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

    def create(self, validated_data):
        uuid = self.context.get("uuid")
        user_id = self.context.get("user_id")
        username = validated_data.get("username")
        password = validated_data.get("password")
        credentials = f"{username}:{password}"
        credentials_bytes = credentials.encode("utf-8")
        encoded_credentials = base64.b64encode(credentials_bytes).decode("utf-8")
        auth_header = f"Basic {encoded_credentials}"

        try:
            sheet = Sheet.objects.get(id=uuid, user_id=user_id)
            sheet.authorization = encoded_credentials
            sheet.auth_type = "Basic"
            sheet.save()
        except Sheet.DoesNotExist:
            raise ValidationError("Sheet not found.")

        return auth_header


class BearerTokenSerializer(serializers.Serializer):
    token = serializers.CharField()

    def create(self, validated_data):
        uuid = self.context.get("uuid")
        user_id = self.context.get("user_id")
        token = self.validated_data.get("token")
        try:
            sheet = Sheet.objects.get(id=uuid, user_id=user_id)
            sheet.authorization = token
            sheet.auth_type = "Bearer"
            sheet.save()
        except Sheet.DoesNotExist:
            raise ValidationError("Sheet not found.")
        return {"token": token}


class NoneAuthSerializer(serializers.Serializer):
    def create(self, validated_data):
        uuid = self.context.get("uuid")
        user_id = self.context.get("user_id")
        try:
            sheet = Sheet.objects.get(id=uuid, user_id=user_id)
            sheet.authorization = None
            sheet.auth_type = "None"
            sheet.save()
        except Sheet.DoesNotExist:
            raise ValidationError("Sheet not found.")
        return {"Authentication": "None"}


class TemplateSheetSerializer(serializers.ModelSerializer):
    class Meta:
        model = TemplateSheet
        fields = [
            "sheet",
            "title",
            "header_txt",
            "footer_txt",
            "header_pair",
        ]
