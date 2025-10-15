# apps/files/serializers.py
from rest_framework import serializers
from .models import File, FileVersion
from apps.folders.serializers import FolderSerializer
from apps.folders.models import Folder

class FileVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = FileVersion
        fields = ("id", "version_number", "storage_name", "encrypted_size", "checksum", "nonce_b64", "created_at")

class FileSerializer(serializers.ModelSerializer):
    versions = FileVersionSerializer(many=True, read_only=True)
    folder = serializers.PrimaryKeyRelatedField(queryset=Folder.objects.all(), required=False, allow_null=True)

    class Meta:
        model = File
        fields = ("id","user","folder","file_name","storage_name","original_checksum","current_checksum","size","version","is_deleted","created_at","updated_at","versions")
        read_only_fields = ("id","user","storage_name","original_checksum","current_checksum","size","version","is_deleted","created_at","updated_at","versions")

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["folder"] = instance.folder.id if instance.folder else None
        return data
