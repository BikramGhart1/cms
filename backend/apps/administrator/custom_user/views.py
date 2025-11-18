# views.py
from rest_framework import viewsets
from .models import CustomUser
from apps.administrator.roles.models import Roles

from .serializers import CustomUserSerializer, RoleSerializer

class RoleViewSet(viewsets.ModelViewSet):
    queryset = Roles.objects.all()
    serializer_class = RoleSerializer

class UserViewSet(viewsets.ModelViewSet):
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer
