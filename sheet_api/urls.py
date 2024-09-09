from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    path("admin/", admin.site.urls),
    path("oauth/", include("authentication.urls")),
    path("api/", include("sheet_op.urls")),
    path("auth/", include("djoser.urls.jwt")),
]
