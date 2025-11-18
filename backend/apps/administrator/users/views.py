from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework import status, viewsets, permissions
from rest_framework.decorators import action
from django.utils import timezone
from apps.administrator.users.models import UserRole
from apps.administrator.roles.models import Roles
from django.contrib.auth.models import User
from .serializers import UserRoleSerializer, CreateUserRoleSerializer, UserSerializer
from decorators.decorators import permission_required
from utils.paginator import get_paginated_queryset
from rest_framework.exceptions import ValidationError
from django.db.models import Prefetch


class UserRoleViewSet(viewsets.ModelViewSet):
    queryset = User.objects.exclude(username="superadmin").prefetch_related("userrole_set__role", Prefetch("customuser__parents", queryset=User.objects.all(), to_attr="parents_list"))
    serializer_class = UserRoleSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ["create", "update"]:
            return CreateUserRoleSerializer
        return UserRoleSerializer

    @permission_required("user", "Browse")
    def list(self, request, *args, **kwargs):
        try:
            users = self.queryset

            # Filtering logic
            username = request.GET.get("username", "")
            last_name = request.GET.get("last_name", "")
            first_name = request.GET.get("first_name", "")
            is_active = request.GET.get("is_active", None)

            if username:
                user_ids = username.split(",")
                users = users.filter(id__in=user_ids)
            if last_name:
                last_ids = last_name.split(",")
                users = users.filter(id__in=last_ids)
            if first_name:
                first_ids = first_name.split(",")
                users = users.filter(id__in=first_ids)
            if is_active is not None:
                is_active = is_active.lower() == "true"
                users = users.filter(is_active=is_active)

            # Sorting logic
            sort_column = request.GET.get("sort_column", "id")  # Default to 'id' if not provided
            sort_order = request.GET.get("sort_order", "asc")
            if sort_column:
                order_prefix = "" if sort_order == "asc" else "-"
                users = users.order_by(f"{order_prefix}{sort_column}")

            # Pagination
            per_page = int(request.GET.get("per_page", 50))  # Default to 50 items per page
            pagination_data = get_paginated_queryset(users, request, per_page=per_page)

            # Serialize users with roles
            serialized_data = [
                {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "is_active": user.is_active,
                    "roles": list(user.userrole_set.values("role__id", "role__role_name")),
                    "parents": [{"id": parent.id, "first_name": parent.first_name, "last_name": parent.last_name} for parent in user.customuser.parents_list],
                }
                for user in pagination_data["page_obj"]
            ]

            return Response(
                {
                    "user_roles": serialized_data,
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
            raise APIException(f"Error fetching users: {str(e)}")

    @permission_required("user", "Create")
    def create(self, request, *args, **kwargs):
        try:
            data = request.data.copy()
            user_data = data.get("user")
            roles_data = data.get("role", [])
            password = user_data["password"]
            parent_ids = data.get("parents", [])
            phone_number = data.get("phone_number", None)
            is_dsr_account_status = data.get("is_dsr_account_status", False)

            # Check if username already exists
            if User.objects.filter(username=user_data["username"]).exists():
                raise ValidationError({"user": {"username": ["A user with that username already exists."]}})

            user = User(**user_data)
            if password:
                user.set_password(password)
            user.save()

            user_roles = [UserRole(user=user, role_id=role_id) for role_id in roles_data]
            UserRole.objects.bulk_create(user_roles)

            if parent_ids:
                parents = User.objects.filter(id__in=parent_ids)
                user.customuser.parents.add(*parents)

            user.customuser.is_dsr_account_status = is_dsr_account_status
            user.customuser.phone_number = phone_number
            user.customuser.save()
            return Response(
                {
                    "message": "User created successfully.",
                },
                status=status.HTTP_200_OK,
            )
        except Exception as e:
            raise APIException(f"Error creating user role: {str(e)}")

    @permission_required("user", "Edit")
    def update(self, request, *args, **kwargs):
        try:
            data = request.data.copy()
            user_data = data.get("user")
            roles_data = data.get("role", [])
            parent_ids = data.get("parents", None)
            password = user_data.get("password", None)
            phone_number = data.get("phone_number", None)
            is_dsr_account_status = data.get("is_dsr_account_status", None)

            # Get the user instance to update
            user_instance = self.get_object()
            user_serializer = UserSerializer(user_instance, data=user_data, partial=True)

            # Check if the username is being updated
            if "username" in user_data and user_data["username"] != user_instance.username:
                if User.objects.filter(username=user_data["username"]).exists():
                    raise ValidationError({"user": {"username": ["A user with that username already exists."]}})

            # Validate the user serializer and save the user data
            if user_serializer.is_valid():
                user_serializer.save()
                print("User updated successfully.")

                # If password is provided, update the password
                if password:
                    user_instance.set_password(password)
                    user_instance.save()
                    print("Password updated successfully.")

            # Handle the roles update
            if roles_data:
                # Remove the existing roles for the user
                UserRole.objects.filter(user=user_instance).delete()

                # Create new user-role associations
                user_roles = [UserRole(user=user_instance, role_id=role_id) for role_id in roles_data]
                UserRole.objects.bulk_create(user_roles)

            if parent_ids:
                parents = User.objects.filter(id__in=parent_ids)
                user_instance.customuser.parents.set(parents)
            else:
                user_instance.customuser.parents.clear()

            if is_dsr_account_status is not None:
                user_instance.customuser.is_dsr_account_status = is_dsr_account_status
                user_instance.customuser.phone_number = phone_number
                user_instance.customuser.save()

            return Response(
                {
                    "message": "User and roles updated successfully.",
                },
                status=status.HTTP_200_OK,
            )
        except Exception as e:
            raise APIException(f"Error updating user role: {str(e)}")

    @permission_required("user", "Delete")
    def destroy(self, request, *args, **kwargs):
        try:
            # Get the UserRole instance
            user = self.get_object()
            user.delete()

            return Response({"message": "User role and associated user data deleted successfully."}, status=status.HTTP_204_NO_CONTENT)
        except Exception as e:
            raise APIException(f"Error deleting user role or user data: {str(e)}")

    @permission_required("user", "Browse")
    def retrieve(self, request, *args, **kwargs):
        try:
            user = self.get_object()
            # user = user_role_instance.user  # The `user` is linked through the UserRole model
            user_serializer = UserSerializer(user)
            roles = user.userrole_set.values("role__id", "role__role_name")
            parents = [{"value": parent.id, "label": parent.first_name + " " + parent.last_name} for parent in user.customuser.parents_list]  # Access the parents list
            phone_number = user.customuser.phone_number
            response_data = {
                "user": user_serializer.data,  # User data
                "role": [{"value": role["role__id"], "label": role["role__role_name"]} for role in roles],  # Role data
                "parents": parents,
                "phone_number": phone_number,
            }

            return Response(response_data, status=status.HTTP_200_OK)
        except Exception as e:
            raise APIException(f"Error retrieving user role: {str(e)}")

    @action(detail=False, methods=["get"])
    @permission_required("user", "Browse")
    def user_roles(self, request, *args, **kwargs):
        """
        Get roles for a specific user.
        """
        try:
            user_id = request.query_params.get("user_id")
            if user_id:
                user_roles = UserRole.objects.filter(user_id=user_id)
                serializer = self.get_serializer(user_roles, many=True)
                return Response(serializer.data)
            return Response({"error": "User ID not provided"}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            raise APIException(f"Error fetching user roles for user ID: {str(e)}")
