# apps/files/models.py
from django.db import models
from django.contrib.auth.models import User
import uuid
from apps.folders.models import Folder

def encrypted_upload_path(instance, filename):
    # store encrypted binary under media/encrypted/<user_id>/<uuid>.bin
    return f"encrypted/{instance.user.id}/{instance.storage_name}"

class File(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="files")
    folder = models.ForeignKey(Folder, null=True, blank=True, on_delete=models.SET_NULL, related_name="files")
    file_name = models.CharField(max_length=1024)
    storage_name = models.CharField(max_length=128, unique=True)  # actual filename in storage e.g., uuid.bin
    encrypted_file = models.FileField(upload_to=encrypted_upload_path, null=True, blank=True)
    original_checksum = models.CharField(max_length=64)  # sha256 hex
    current_checksum = models.CharField(max_length=64)
    size = models.BigIntegerField(default=0)
    version = models.IntegerField(default=1)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.file_name} ({self.user_id})"
    
    def latest_version(self):
        return self.versions.filter(storage_name=self.storage_name).first()


class FileVersion(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    file = models.ForeignKey(File, on_delete=models.CASCADE, related_name="versions")
    version_number = models.IntegerField()
    storage_name = models.CharField(max_length=128)
    encrypted_size = models.BigIntegerField()
    checksum = models.CharField(max_length=64)
    nonce_b64 = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-version_number"]
