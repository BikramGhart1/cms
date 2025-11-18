from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from .models import SetPermission

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import SetPermission
from apps.administrator.roles.models import Roles
from apps.administrator.menu.models import Menu
from apps.administrator.permission_type.models import PermissionType
from .serializers import RoleSerializer, PermissionTypeSerializer, MenuSerializer, PermissionSerializer
from django.core.cache import cache


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_roles_permissions(request):
    user = request.user
    roles = user.userrole_set.select_related('role__home_page').values('role__id', 'role__role_name','role__home_page__url')
    home_page = roles[0]['role__home_page__url'] if roles else None
    role_ids = [role['role__id'] for role in roles]
    role_name = [role['role__role_name'] for role in roles]
    
    permissions = (
        SetPermission.objects
        .filter(role_id__in=role_ids)
        .select_related('menu', 'permission_type')
        .values('menu__slug', 'permission_type__name')
    )
    
    permission_dict = {}
    for perm in permissions:
        menu_slug = perm['menu__slug']
        permission_type = perm['permission_type__name']
        if menu_slug not in permission_dict:
            permission_dict[menu_slug] = []
        if permission_type not in permission_dict[menu_slug]:
            permission_dict[menu_slug].append(permission_type)
    
    # Format response
    response = {
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
        },
        "roles": list(role_name),
        "home_page": home_page,
        "permission": permission_dict,
    }
    
    return JsonResponse(response)



class RoleListView(APIView):
    def get(self, request):
        roles = Roles.objects.all()
        serializer = RoleSerializer(roles, many=True)
        return Response(serializer.data)

class PermissionTypeListView(APIView):
    def get(self, request):
        types = PermissionType.objects.all()
        serializer = PermissionTypeSerializer(types, many=True)
        return Response(serializer.data)

class MenuListView(APIView):
    def get(self, request):
        menus = Menu.objects.filter(parent__isnull=True)
        serializer = MenuSerializer(menus, many=True)
        return Response(serializer.data)

class PermissionsByRoleView(APIView):
    def get(self, request, role_id):
        permissions = SetPermission.objects.filter(role_id=role_id)
        serializer = PermissionSerializer(permissions, many=True)
        return Response({"permissions": serializer.data})

    def post(self, request):
        cache.delete('role_menu_permissions')
        role_id = request.data.get('role_id')
        permissions = request.data.get('permissions')
        if not role_id or not permissions:
            return Response({"error": "Invalid data"}, status=status.HTTP_400_BAD_REQUEST)

        # Clear existing permissions for the role
        SetPermission.objects.filter(role_id=role_id).delete()

        # Save new permissions
        for key, allowed in permissions.items():
            menu_id, permission_type_id = key.split('_')
        try:
            for key, allowed in permissions.items():
                menu_id, permission_type_id = key.split('_')
                if allowed:
                    SetPermission.objects.create(
                        role_id=role_id,
                        menu_id=menu_id,
                        permission_type_id=permission_type_id,
                        has_permission=allowed
                    )
            return Response({"message": "Permissions updated successfully"}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    


