from django.db import models
from django.conf import settings
from uuid import uuid4


class Sheet(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    project_name = models.CharField(max_length=255)
    sheet_id = models.CharField(max_length=44)
    sheet_access_token = models.CharField(max_length=300)
    sheet_refresh_token = models.CharField(max_length=300)

    
class SheetTitle(models.Model):
    title = models.CharField(max_length=255)
    sheet_title = models.ForeignKey(Sheet, on_delete=models.CASCADE, related_name="sheet_title")
    