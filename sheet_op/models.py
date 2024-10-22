from django.db import models
from django.conf import settings
from uuid import uuid4


class Sheet(models.Model):
    AUTH_TYPE_NONE = "None"
    AUTH_TYPE_BASIC = "Basic"
    AUTH_TYPE_BEARER = "Bearer"

    AUTH_TYPE_CHOICES = [
        (AUTH_TYPE_NONE, "None"),
        (AUTH_TYPE_BASIC, "Basic"),
        (AUTH_TYPE_BEARER, "Bearer"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid4)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    project_name = models.CharField(max_length=255)
    sheet_id = models.CharField(max_length=44)
    authorization = models.TextField(null=True, blank=True)
    auth_type = models.CharField(
        max_length=10, choices=AUTH_TYPE_CHOICES, default=AUTH_TYPE_NONE
    )

    def save(self, *args, **kwargs):
        if self.project_name:
            self.project_name = self.project_name.replace(" ", "-")
        super().save(*args, **kwargs)


class SheetTitle(models.Model):
    title = models.CharField(max_length=255)
    sheet = models.ForeignKey(
        Sheet, on_delete=models.CASCADE, related_name="sheet_title"
    )


class TemplateSheet(models.Model):
    sheet = models.OneToOneField(
        Sheet, on_delete=models.CASCADE, related_name="template"
    )
    template_name = models.CharField(max_length=255)
    header_txt = models.TextField()
    footer_txt = models.TextField()
    header_pair = models.JSONField()
