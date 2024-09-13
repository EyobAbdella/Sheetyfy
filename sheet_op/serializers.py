from rest_framework import serializers
from .models import Sheet, SheetTitle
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


class SheetTitleSerializer(serializers.ModelSerializer):
    class Meta:
        model = SheetTitle
        fields = ["id", "title"]


class CreateSheetSerializer(serializers.ModelSerializer):
    sheet_titles = SheetTitleSerializer(many=True)

    class Meta:
        model = Sheet
        fields = ["id", "user", "project_name", "sheet_id", "sheet_titles"]

    def create(self, validated_data):
        sheet_titles_data = validated_data.pop("sheet_titles", [])

        sheet = Sheet.objects.create(**validated_data)

        for title_data in sheet_titles_data:
            SheetTitle.objects.create(sheet=sheet, **title_data)

        return sheet
