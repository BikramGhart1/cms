from rest_framework.routers import DefaultRouter
from .views import TemplatesViewSet

router = DefaultRouter()
router.register(r'templates', TemplatesViewSet, basename='template')

urlpatterns = router.urls
