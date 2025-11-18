from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.generics import UpdateAPIView, DestroyAPIView
from rest_framework.exceptions import APIException

from .models import Roles
from .serializers import RolesSerializer, MenuSerializer
from apps.administrator.menu.models import Menu
from utils.permissions import has_permission
from utils.paginator import get_paginated_queryset
from decorators.decorators import permission_required


class RolesAPIView(APIView):
    """
    API endpoint for listing and creating Roles
    """
    # @permission_required('roles', 'Browse')
    def get(self, request, *args, **kwargs):
        try:
           
            roles = Roles.objects.all().order_by("id").select_related('home_page')

            role_name = request.GET.getlist("role_name[]", "")
            descriptions = request.GET.get("descriptions[]", "")
            home_page = request.GET.get("home_page", "")
            isRole = request.GET.get("isRole", None)

            # Convert isRole to boolean
            if isRole is not None:
                isRole = isRole.lower() == "true"

            # Apply filters
            if role_name:
                roles = roles.filter(id__in=role_name)
            if descriptions:
                roles = roles.filter(id__in=descriptions)
            if home_page:
                roles = roles.filter(home_page__icontains=home_page)
            if isRole is not None:
                roles = roles.filter(isRole=isRole)

            # Apply sorting
            sort_column = request.GET.get("sort_column", None)
            sort_order = request.GET.get("sort_order", "asc")
            if sort_column:
                roles = roles.order_by(sort_column if sort_order == "asc" else f"-{sort_column}")

            # Serialize menus
            menus = Menu.objects.all()
            menu_serializer = MenuSerializer(menus, many=True)

            # Paginate roles
            per_page = int(request.GET.get("per_page", 10))
            pagination_data = get_paginated_queryset(roles, request, per_page=per_page)
            serializer = RolesSerializer(pagination_data["page_obj"], many=True)

            # Response data
            return Response(
                {
                    "roles": serializer.data,
                    "menus": menu_serializer.data,
                    "pagination": {
                        "total": pagination_data["total_items"],
                        "total_pages": pagination_data["total_pages"],
                        "current_page": pagination_data["current_page"],
                        "per_page": pagination_data["per_page"],
                        "page_range": pagination_data["page_range"],
                    },
                },
                status=status.HTTP_200_OK,
            )
        except Exception as e:
            raise APIException(f"Error fetching roles: {str(e)}")

    @permission_required("role", "Create")
    def post(self, request, *args, **kwargs):
        serializer = RolesSerializer(data=request.data)
        if serializer.is_valid():
            parents = request.data.get("parents", [])
            role = serializer.save()
            if parents:
                role.parents.set(parents)
            return Response(
                {"message": "Role Created Successfully!", "role": serializer.data},
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ParentListView(APIView):
    """
    API endpoint for listing parent menus
    """

    def get(self, request):
        parent_roles = Roles.objects.all()  
        serializer = RolesSerializer(parent_roles, many=True)
        return Response(serializer.data)


class RolesUpdateAPIView(UpdateAPIView):
    """
    API endpoint for updating a Role
    """
    queryset = Roles.objects.all()
    serializer_class = RolesSerializer

    @permission_required("role", "Edit")
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        
        if serializer.is_valid():
            parents = request.data.get("parents", None)
            role = serializer.save()
            
            if parents is not None:
                role.parents.set(parents)
                
            return Response(
                {"message": "Role Updated Successfully!", "role": serializer.data},
                status=status.HTTP_200_OK,
            )
                
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RolesDeleteAPIView(DestroyAPIView):
    """
    API endpoint for deleting a Role
    """
    queryset = Roles.objects.all()
    serializer_class = RolesSerializer

    @permission_required("role", "Delete")
    def delete(self, request, *args, **kwargs):
        response = super().delete(request, *args, **kwargs)
        if response.status_code == status.HTTP_204_NO_CONTENT:
            return Response(
                {"message": "Role Deleted Successfully!"}, status=status.HTTP_200_OK
            )
        return response
