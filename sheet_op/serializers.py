from rest_framework import serializers
import re


class GetSheetSerializer(serializers.Serializer):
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
