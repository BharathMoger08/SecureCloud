# apps/folders/serializers.py
from rest_framework import serializers
from .models import Folder

class FolderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Folder
        fields = ("id", "user", "name", "parent", "path", "created_at", "updated_at", "is_deleted")
        read_only_fields = ("id", "user", "path", "created_at", "updated_at", "is_deleted")

    def create(self, validated_data):
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            validated_data["user"] = request.user
        return super().create(validated_data)
