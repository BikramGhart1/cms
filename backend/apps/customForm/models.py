from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class CustomForm(models.Model):
    name = models.CharField(max_length=255)
    schema = models.JSONField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='created_custom_forms')
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='updated_custom_forms')
    deleted_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='deleted_custom_forms')
    
    created_at = models.DateTimeField(default=timezone.now, null=True)
    updated_at = models.DateTimeField(null=True, blank=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    is_deleted = models.BooleanField(default=False, null=True)
    db_table="custom_form"

    def __str__(self):
        return self.name
