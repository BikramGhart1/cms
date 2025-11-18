from django.db import models
from django.contrib.auth.models import User

class Templates(models.Model):
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True) 
    created_by = models.ForeignKey(User, related_name="created_templates", on_delete=models.SET_NULL, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(User, related_name="updated_templates", on_delete=models.SET_NULL, null=True, blank=True)
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    deleted_by = models.ForeignKey(User, related_name="deleted_templates", on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.name