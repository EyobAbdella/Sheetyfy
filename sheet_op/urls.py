from django.urls import path
from . import views

urlpatterns = [
    path("sheet/", views.CreateSheetView.as_view()),
    path("sheet/<str:sheet_title>/", views.SheetView.as_view()),
    path("sheet/<str:sheet_title>/<int:row_id>/", views.SheetDetailView.as_view()),
]
