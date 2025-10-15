from django.db import models
from django.conf import settings
from django.utils import timezone
import uuid

class FileShare(models.Model):
    PERMISSION_CHOICES = [
        ("view", "View Only"),
        ("edit", "Edit"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    file = models.ForeignKey("files.File", on_delete=models.CASCADE, related_name="shares")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="owned_shares")
    shared_with = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="received_shares",
    )

    permission = models.CharField(max_length=10, choices=PERMISSION_CHOICES, default="view")
    token = models.CharField(max_length=256, unique=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    revoked = models.BooleanField(default=False)

    # ✅ New field for public sharing
    is_public = models.BooleanField(default=False)

    def is_valid(self):
        """Check if link is still valid"""
        if self.revoked:
            return False
        if self.expires_at and timezone.now() > self.expires_at:
            return False
        return True

    def __str__(self):
        return f"Share({self.file.filename}) by {self.owner}"
