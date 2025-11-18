from django.apps import AppConfig
import builtins
from utils.globalHelper import dd

class UtilsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'utils'

    def ready(self):
        builtins.dd = dd
