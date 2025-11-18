from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserRoleViewSet

router = DefaultRouter()
router.register(r'users', UserRoleViewSet, basename='user-role')

urlpatterns = [
    path('', include(router.urls)),
]