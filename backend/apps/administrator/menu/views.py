from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.administrator.users.models import UserRole
from apps.administrator.permission_type.models import PermissionType

from utils.paginator import get_paginated_queryset  
from decorators.decorators import permission_required
from rest_framework.generics import UpdateAPIView, DestroyAPIView
from rest_framework.exceptions import APIException
from rest_framework import status
from .models import Menu
from .serializers import MenuSerializer, ParentMenuSerializer
from rest_framework.exceptions import APIException

# SideBar
class SidebarMenuView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        if user.is_superuser:
            top_level_menus = Menu.objects.filter(parent__isnull=True).prefetch_related('children').order_by('position')
        else:
            user_menus = UserRole.objects.filter(user=user).values_list('role_id', flat=True)
            browse_permission = PermissionType.objects.get(name='Browse')

            top_level_menus = Menu.objects.filter(
                parent__isnull=True,
                setpermission__role_id__in=user_menus,
                setpermission__permission_type=browse_permission
            ).distinct().prefetch_related('children')

            def build_menu_hierarchy(menu):
                children = menu.children.filter(
                    setpermission__role_id__in=user_menus,
                    setpermission__permission_type=browse_permission
                ).distinct()
                return {
                    'id': menu.id,
                    'title': menu.title,
                    'url': menu.url,
                    'position': menu.position,
                    'children': [build_menu_hierarchy(child) for child in children]
                }

            menu_hierarchy = [build_menu_hierarchy(menu) for menu in top_level_menus]

        serialized_data = menu_hierarchy if not user.is_superuser else MenuSerializer(top_level_menus, many=True).data
        return Response(serialized_data)
     

# API VIEW:
from django.db.models import Q

class MenuAPIView(APIView):

    @permission_required('menu', 'Browse')
    def get(self, request, *args, **kwargs):
        try:
            menus = Menu.objects.all().order_by('id')

            # Build dynamic Q object for searching

            parent_id = request.GET.get('parent_id', '')
            parent_title = request.GET.get('parent_title', '')
            title = request.GET.getlist('title[]', '')
            slug = request.GET.get('slug', '')
            url = request.GET.get('url', '')
            position = request.GET.get('position', '')

            query = Q()

            if parent_id:
                query &= Q(parent__id=parent_id)
            if parent_title:
                query &= Q(parent__title__icontains=parent_title)
            if title:
                query &= Q(id__in=title)
            if slug:
                query &= Q(slug__icontains=slug)
            if url:
                query &= Q(url=url)
            if position:
                query &= Q(position__icontains=position)

            # Apply the query to filter menus
            menus = menus.filter(query)

            # Sorting logic
            sort_column = request.GET.get('sort_column', None)
            sort_order = request.GET.get('sort_order', 'asc')

            if sort_column:
                if sort_order == 'asc':
                    menus = menus.order_by(sort_column)
                else:
                    menus = menus.order_by(f'-{sort_column}')

            # Pagination
            per_page = int(request.GET.get('per_page', 50))
            pagination_data = get_paginated_queryset(menus, request, per_page=per_page)
            serializer = MenuSerializer(pagination_data['page_obj'], many=True)

            return Response({
                'menus': serializer.data,
                'pagination': {
                    'total': pagination_data['total_items'],
                    'total_pages': pagination_data['total_pages'],
                    'current_page': pagination_data['current_page'],
                    'per_page': pagination_data['per_page'],
                    'page_range': pagination_data['page_range'],
                },
            }, status=status.HTTP_200_OK)

        except Exception as e:
            raise APIException(f"Error fetching menus: {str(e)}")


    @permission_required('menu', 'Create')
    def post(self, request, *args, **kwargs):
        serializer = MenuSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Menu Created Successfully!", "menu": serializer.data}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ParentMenuListView(APIView):
    def get(self, request):
        parent_menus = Menu.objects.all()  
        serializer = ParentMenuSerializer(parent_menus, many=True)
        return Response(serializer.data)

class MenuUpdateAPIView(UpdateAPIView):
    """
    API endpoint for updating a menu
    """
    queryset = Menu.objects.all()
    serializer_class = MenuSerializer

    @permission_required('menu', 'Edit')
    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        if response.status_code == status.HTTP_200_OK:
            return Response({"message": "menu Updated Successfully!", "menu": response.data}, status=status.HTTP_200_OK)
        return response

class MenuDeleteAPIView(DestroyAPIView):
    """
    API endpoint for deleting a menu
    """
    queryset = Menu.objects.all()
    serializer_class = MenuSerializer

    @permission_required('menu', 'Delete')
    def delete(self, request, *args, **kwargs):
        response = super().delete(request, *args, **kwargs)
        if response.status_code == status.HTTP_204_NO_CONTENT:
            return Response({"message": "Menuu Deleted Successfully!"}, status=status.HTTP_200_OK)
        return response
