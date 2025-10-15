# apps/folders/views.py
from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from .models import Folder
from .serializers import FolderSerializer

class IsOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.user_id == request.user.id

class FolderViewSet(viewsets.ModelViewSet):
    serializer_class = FolderSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    lookup_field = "id"

    def get_queryset(self):
        # list only folders for the logged-in user and not deleted
        user = self.request.user
        return Folder.objects.filter(user=user, is_deleted=False)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
