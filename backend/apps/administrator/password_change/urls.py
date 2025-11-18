from django.urls import path
from .views import ChangePasswordView, UserProfileView

urlpatterns = [
    path('change-password/', ChangePasswordView.as_view(), name='change-password'),
    path('user-profile/', UserProfileView.as_view(), name='user-profile'),
]
