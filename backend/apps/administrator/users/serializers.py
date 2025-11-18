from rest_framework import serializers
from django.contrib.auth.models import User
from apps.administrator.roles.models import Roles
from apps.administrator.users.models import UserRole
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User

class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Roles
        fields = ['id', 'role_name']

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False,allow_null=True, allow_blank=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'password', 'is_active']

    def create(self, validated_data):
        """
        Handle user creation with hashed passwords.
        """
        password = validated_data.pop('password', None)
        user = User(**validated_data)
        if password:
            user.set_password(password)  
        user.save()
        return user

    def update(self, instance, validated_data):
        """
        Handle user update with hashed passwords.
        """
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)  
        instance.save()
        return instance

class UserRoleSerializer(serializers.ModelSerializer):
    user = UserSerializer()  
    role = serializers.SerializerMethodField()

    class Meta:
        model = UserRole
        fields = ['id', 'user', 'role']

    def get_role(self, obj):
        return [
            {"value": role["role__id"], "label": role["role__role_name"]}
            for role in obj.user.userrole_set.values("role__id", "role__role_name")
        ]

class CreateUserRoleSerializer(serializers.ModelSerializer):
    """
    Serializer for creating/updating user roles with user and multiple role details.
    """
    user = UserSerializer()
    role = serializers.ListField(
        child=serializers.PrimaryKeyRelatedField(queryset=Roles.objects.all())
    )

    class Meta:
        model = UserRole
        fields = ['user', 'role']

    def validate_role(self, roles_data):
        """
        Validate the list of role IDs.
        """
        if not roles_data:
            raise ValidationError("The role list cannot be empty.")
        
        invalid_roles = [role_id for role_id in roles_data if not Roles.objects.filter(id=role_id).exists()]
        if invalid_roles:
            raise ValidationError(f"The following role IDs do not exist: {invalid_roles}")
        
        return roles_data

    def create(self, validated_data):
        user_data = validated_data.pop('user')
        roles_data = validated_data.pop('role', [])
        password = user_data.pop('password', None)

        # Check if username already exists
        if User.objects.filter(username=user_data['username']).exists():
            raise ValidationError({"user": {"username": ["A user with that username already exists."]}})
        
        user = User(**user_data)
        if password:
            user.set_password(password)
        user.save()

        user_roles = [
            UserRole(user=user, role_id=role_id) for role_id in roles_data
        ]
        UserRole.objects.bulk_create(user_roles)
        return {"user": user, "roles": roles_data}

    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', None)
        roles_data = validated_data.pop('role', [])

        # Update user information
        if user_data:
            password = user_data.pop('password', None)
            new_username = user_data.get('username', None)
            
            # Check if username is being updated
            if new_username and new_username != instance.user.username:
                if User.objects.filter(username=new_username).exists():
                    raise ValidationError({"user": {"username": ["A user with that username already exists."]}})
            
            user_serializer = UserSerializer(instance.user, data=user_data, partial=True)
            if user_serializer.is_valid():
                user = user_serializer.save()
                if password:
                    user.set_password(password)
                    user.save()

        # Update roles
        if roles_data:
            UserRole.objects.filter(user=instance.user).delete()  # Remove existing roles
            user_roles = [
                UserRole(user=instance.user, role_id=role_id) for role_id in roles_data
            ]
            UserRole.objects.bulk_create(user_roles)

        return instance
