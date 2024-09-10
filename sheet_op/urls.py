from django.urls import path
from . import views

urlpatterns = [path("sheet/", views.SheetView.as_view())]
