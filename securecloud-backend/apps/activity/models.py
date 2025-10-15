# apps/activity/models.py
from django.db import models
from django.contrib.auth.models import User
import uuid

class Activity(models.Model):
    ACTION_CHOICES = [
        ("upload", "upload"),
        ("edit", "edit"),
        ("download", "download"),
        ("delete", "delete"),
        ("folder_create", "folder_create"),
        ("folder_delete", "folder_delete"),
        ("share", "share"),
        ("integrity_alert", "integrity_alert"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="activities")
    action_type = models.CharField(max_length=32, choices=ACTION_CHOICES)
    target_type = models.CharField(max_length=16)  # "file" or "folder"
    target_id = models.CharField(max_length=128, null=True, blank=True)
    detail = models.JSONField(null=True, blank=True)  # optional structured details
    status = models.CharField(max_length=16, default="success")  # success/failed
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user_id} {self.action_type} {self.target_type}:{self.target_id} @ {self.created_at}"
