# apps/folders/models.py
from django.db import models
from django.contrib.auth.models import User
import uuid

class Folder(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="folders")
    name = models.CharField(max_length=255)
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.CASCADE, related_name="children")
    path = models.CharField(max_length=1024, blank=True)  # e.g., /<username>/docs/work
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False)

    class Meta:
        unique_together = ("user", "parent", "name")
        ordering = ["-updated_at"]

    def save(self, *args, **kwargs):
        # compute path
        if self.parent:
            self.path = f"{self.parent.path.rstrip('/')}/{self.name}"
        else:
            self.path = f"/{self.user.username}/{self.name}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.path}"
