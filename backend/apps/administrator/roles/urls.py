from django.urls import path
from .views import RolesAPIView, RolesUpdateAPIView, RolesDeleteAPIView, ParentListView

urlpatterns = [
    path('roles/', RolesAPIView.as_view(), name='roles-list-create'),  # List and create
    path('roles/<int:pk>/', RolesUpdateAPIView.as_view(), name='roles-update'),  # Update
    path('roles/<int:pk>/delete/', RolesDeleteAPIView.as_view(), name='roles-delete'),  # Delete
     path('roles/parents/', ParentListView.as_view(), name='parent-role-list'),
    # path('api/home-list/', get_home_list, name='home-list'),

]
