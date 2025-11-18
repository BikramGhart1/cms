from rest_framework import serializers
from .models import Templates

class TemplatesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Templates
        fields = ['id', 'name', 'description', 'created_at', 'created_by', 
                  'updated_at', 'updated_by', 'is_deleted', 'deleted_at', 'deleted_by']
        read_only_fields = ['id', 'created_at', 'created_by', 'updated_at', 
                            'updated_by', 'deleted_at', 'deleted_by']
