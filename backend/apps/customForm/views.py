# from rest_framework.exceptions import APIException
# from rest_framework.response import Response
# from rest_framework import status, viewsets, permissions
# from .models import CustomForm
# from .serializers import CustomFormSerializer
# from decorators.decorators import permission_required
# from utils.paginator import get_paginated_queryset
# from django.utils import timezone


# class CustomFormViewSet(viewsets.ModelViewSet):
#     queryset = CustomForm.objects.filter(is_deleted=False)
#     serializer_class = CustomFormSerializer
#     permission_classes = [permissions.IsAuthenticated]
#     menu_slug = 'custom-form'

#     @permission_required(menu_slug, 'Browse')
#     def list(self, request, *args, **kwargs):
#         try:
#             forms = CustomForm.objects.filter(is_deleted=False)
#             name = request.GET.get('name', '')
#             is_deleted = request.GET.get('is_deleted', None)

#             if name:
#                 forms = forms.filter(name__icontains=name)
#             if is_deleted is not None:
#                 is_deleted = is_deleted.lower() == 'true'
#                 forms = forms.filter(is_deleted=is_deleted)

#             # Sorting logic
#             sort_column = request.GET.get('sort_column', None)
#             sort_order = request.GET.get('sort_order', 'asc')
#             if sort_column:
#                 if sort_order == 'asc':
#                     forms = forms.order_by(sort_column)
#                 else:
#                     forms = forms.order_by(f'-{sort_column}')

#             # Pagination logic
#             per_page = int(request.GET.get('per_page', 10))
#             pagination_data = get_paginated_queryset(forms, request, per_page=per_page)
#             serializer = CustomFormSerializer(pagination_data['page_obj'], many=True)

#             return Response({
#                 'forms': serializer.data,
#                 'pagination': {
#                     'total': pagination_data['total_items'],
#                     'total_pages': pagination_data['total_pages'],
#                     'current_page': pagination_data['current_page'],
#                     'per_page': pagination_data['per_page'],
#                     'page_range': pagination_data['page_range'],
#                 },
#             }, status=status.HTTP_200_OK)
#         except Exception as e:
#             raise APIException(f"Error fetching forms: {str(e)}")

#     @permission_required(menu_slug, 'Create')
#     def create(self, request, *args, **kwargs):
#         try:
#             request.data['created_by'] = request.user.id
#             return super().create(request, *args, **kwargs)
#         except Exception as e:
#             raise APIException(f"Error creating form: {str(e)}")

#     @permission_required(menu_slug, 'Edit')
#     def update(self, request, *args, **kwargs):
#         try:
#             request.data['updated_by'] = request.user.id
#             request.data['updated_at'] = timezone.now()
#             return super().update(request, *args, **kwargs)
#         except Exception as e:
#             raise APIException(f"Error updating form: {str(e)}")

#     @permission_required(menu_slug, 'Delete')
#     def destroy(self, request, *args, **kwargs):
#         try:
#             instance = self.get_object()
#             instance.is_deleted = True
#             instance.deleted_at = timezone.now()
#             instance.deleted_by = request.user
#             instance.save()
#             return Response(
#                 {"message": "Form soft-deleted successfully."},
#                 status=status.HTTP_204_NO_CONTENT
#             )
#         except Exception as e:
#             raise APIException(f"Error deleting form: {str(e)}")

#     @permission_required(menu_slug, 'Browse')
#     def retrieve(self, request, *args, **kwargs):
#         try:
#             return super().retrieve(request, *args, **kwargs)
#         except Exception as e:
#             raise APIException(f"Error retrieving form: {str(e)}")
