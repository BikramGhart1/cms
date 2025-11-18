from django.urls import path
from .views import *

urlpatterns = [
    path('user-roles-permissions/', get_user_roles_permissions, name='user_roles_permissions'),
    path('roles/', RoleListView.as_view(), name='roles'),
    path('permission-typess/', PermissionTypeListView.as_view(), name='permission-types'),
    path('menus/', MenuListView.as_view(), name='menus'),
    path('permissions/<int:role_id>/', PermissionsByRoleView.as_view(), name='permissions-by-role'),
    path('permissions/', PermissionsByRoleView.as_view(), name='permissions'),
]