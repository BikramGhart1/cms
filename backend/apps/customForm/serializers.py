from rest_framework import serializers
from .models import CustomForm

class CustomFormSerializer(serializers.ModelSerializer):
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    updated_by_username = serializers.CharField(source='updated_by.username', read_only=True)
    deleted_by_username = serializers.CharField(source='deleted_by.username', read_only=True)

    class Meta:
        model = CustomForm
        fields = [
            'id',
            'name',
            'schema',
            'created_by',
            'updated_by',
            'deleted_by',
            'created_at',
            'updated_at',
            'deleted_at',
            'is_deleted',
            'created_by_username',
            'updated_by_username',
            'deleted_by_username',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'deleted_at', 'is_deleted', 
                            'created_by_username', 'updated_by_username', 'deleted_by_username']
