from rest_framework import serializers
from .models import Roles
from apps.administrator.menu.models import Menu


class MenuSerializer(serializers.ModelSerializer):
    class Meta:
        model = Menu
        fields = ["id", "title"]


class RolesSerializer(serializers.ModelSerializer):
    home_page = serializers.PrimaryKeyRelatedField(queryset=Menu.objects.all(), required=False, allow_null=True)
    home_page_title = serializers.CharField(source="home_page.title", read_only=True)
    parents = serializers.PrimaryKeyRelatedField(many=True, queryset=Roles.objects.all(), required=False)
    children = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = Roles
        fields = ["id", "role_name", "descriptions", "isRole", "home_page", "home_page_title", "role_type", "parents", "children"]
