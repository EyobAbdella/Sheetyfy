from django.urls import path
from . import views

urlpatterns = [path("sheet/read", views.GetSheet.as_view())]
