from django.urls import path, re_path
from . import views

urlpatterns = [
    path("sheet/", views.CreateSheetView.as_view()),
    path("sheet/templates", views.SheetTemplateView.as_view()),
    path("sheet/projects", views.SheetProjects.as_view()),
    re_path(
        r"^sheet/template/setting/(?P<uuid>[a-fA-F0-9\-]{36})/(?P<sheet_title>[^/]+)/$",
        views.TemplateSettingView.as_view(),
    ),
    re_path(
        r"^sheet/(?P<uuid>[a-fA-F0-9\-]{36})/(?P<project_name>[^/]+)/(?P<sheet_title>[^/]+)/header/$",
        views.HeaderView.as_view(),
    ),
    re_path(
        r"^sheet/(?P<uuid>[a-fA-F0-9\-]{36})/(?P<project_name>[^/]+)/(?P<sheet_title>[^/]+)/$",
        views.SheetView.as_view(),
    ),
    re_path(
        r"^sheet/(?P<uuid>[a-fA-F0-9\-]{36})/(?P<project_name>[^/]+)/(?P<sheet_title>[^/]+)/(?P<row_id>\d+)/$",
        views.SheetDetailView.as_view(),
    ),
    re_path(
        r"^sheet/(?P<uuid>[a-fA-F0-9\-]{36})/(?P<project_name>[^/]+)/$",
        views.SheetTitleView.as_view(),
    ),
    re_path(
        r"^sheet/(?P<uuid>[a-fA-F0-9\-]{36})/(?P<project_name>[^/]+)/auth/basic/$",
        views.BasicSheetAuthView.as_view(),
    ),
    re_path(
        r"^sheet/(?P<uuid>[a-fA-F0-9\-]{36})/(?P<project_name>[^/]+)/auth/bearer-token/$",
        views.BearerTokenAuthView.as_view(),
    ),
    re_path(
        r"^sheet/(?P<uuid>[a-fA-F0-9\-]{36})/(?P<project_name>[^/]+)/auth/none/$",
        views.NoneAuthView.as_view(),
    ),
]
