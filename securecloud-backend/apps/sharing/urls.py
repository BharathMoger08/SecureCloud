from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FileShareViewSet

router = DefaultRouter()
router.register(r'share', FileShareViewSet, basename='file-share')

urlpatterns = [
    path('', include(router.urls)),
]
