from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from utils.dropdown import DropdownView

api_patterns = [
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("logout/", include("home.urls")),
    path("", include("apps.administrator.roles.urls")),
    path("", include("apps.administrator.menu.urls")),
    path("", include("apps.administrator.set_permission.urls")),
    path("", include("apps.administrator.users.urls")),
    path("", include("apps.administrator.custom_user.urls")),
    path("", include("apps.administrator.permission_type.urls")),
    path("", include("apps.administrator.templates.urls")),
    path("", include("apps.administrator.password_change.urls")),
    path("", include("apps.administrator.templates.urls")),
    path("dropdown/", DropdownView.as_view(), name="dropdown"),
]

urlpatterns = [
    path("api/", include(api_patterns)),
    path("admin/", admin.site.urls),
]
