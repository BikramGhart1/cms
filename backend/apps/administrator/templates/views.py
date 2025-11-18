from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework import status, viewsets, permissions
from django.utils import timezone
from .models import Templates  
from .serializers import TemplatesSerializer
from decorators.decorators import permission_required
from utils.paginator import get_paginated_queryset
import logging
logger = logging.getLogger('django')

class TemplatesViewSet(viewsets.ModelViewSet):
    queryset = Templates.objects.filter(is_deleted=False)
    serializer_class = TemplatesSerializer
    permission_classes = [permissions.IsAuthenticated]

    @permission_required('template', 'Browse')
    def list(self, request, *args, **kwargs):
        try:
            templates = Templates.objects.filter(is_deleted=False)
            name = request.GET.get('name', '')
            
            if name:
                templates = templates.filter(name__icontains=name)

            # Sorting logic
            sort_column = request.GET.get('sort_column', None)
            sort_order = request.GET.get('sort_order', 'asc')

            if sort_column:
                if sort_order == 'asc':
                    templates = templates.order_by(sort_column)
                else:
                    templates = templates.order_by(f'-{sort_column}')

            per_page = int(request.GET.get('per_page', 10))
            pagination_data = get_paginated_queryset(templates, request, per_page=per_page)
            serializer = TemplatesSerializer(pagination_data['page_obj'], many=True)

            return Response({
                'templates': serializer.data,
                'pagination': {
                    'total': pagination_data['total_items'],
                    'total_pages': pagination_data['total_pages'],
                    'current_page': pagination_data['current_page'],
                    'per_page': pagination_data['per_page'],
                    'page_range': pagination_data['page_range'],
                },
            }, status=status.HTTP_200_OK)
        except Exception as e:
            logger.exception(f"Unhandled exception for request {request.path}: {e}")
            raise APIException(f"Error fetching templates: {str(e)}")

    @permission_required('template', 'Create')
    def create(self, request, *args, **kwargs):
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(created_by=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            logger.exception(f"Unhandled exception for request {request.path}: {e}")
            raise APIException(f"Error creating template: {str(e)}")

    @permission_required('template', 'Edit')
    def update(self, request, *args, **kwargs):
        try:
            partial = kwargs.pop('partial', False)
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=partial)
            serializer.is_valid(raise_exception=True)
            serializer.save(updated_by=request.user)
            return Response(serializer.data)
        except Exception as e:
            logger.exception(f"Unhandled exception for request {request.path}: {e}")
            raise APIException(f"Error updating template: {str(e)}")

    @permission_required('template', 'Delete')
    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            instance.is_deleted = True
            instance.deleted_at = timezone.now()
            instance.deleted_by = request.user
            instance.save()
            return Response(
                {"message": "Template deleted successfully."},
                status=status.HTTP_204_NO_CONTENT
            )
        except Exception as e:
            logger.exception(f"Unhandled exception for request {request.path}: {e}")
            raise APIException(f"Error updating template: {str(e)}")

    @permission_required('template', 'Browse')
    def retrieve(self, request, *args, **kwargs):
        try:
            return super().retrieve(request, *args, **kwargs)
        except Exception as e:
            logger.exception(f"Unhandled exception for request {request.path}: {e}")
            raise APIException(f"Error retrieving template: {str(e)}")
