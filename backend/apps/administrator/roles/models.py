from django.db import models
from apps.administrator.menu.models import Menu
class Roles(models.Model):
    role_name=models.CharField(max_length=100)
    descriptions=models.TextField()
    isRole = models.BooleanField(default=False, verbose_name='Active')
    home_page=models.ForeignKey(Menu, on_delete=models.CASCADE, null=True, blank=True, related_name='home_page')
    role_type=models.CharField(max_length=100, null=True, blank=True)
    parents = models.ManyToManyField(
        'self',
        symmetrical=False,
        related_name='children',
        blank=True,
        verbose_name='Parent Roles'
    )
    
    def __str__(self):
        return self.role_name