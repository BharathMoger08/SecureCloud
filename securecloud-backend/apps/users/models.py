# apps/users/models.py
from django.conf import settings
from django.contrib.auth.models import User
from django.db import models
import uuid

def user_profile_image_path(instance, filename):
    # Store in media/profile_images/<username>/<filename>
    return f"profile_images/{instance.user.username}/{filename}"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    mfa_enabled = models.BooleanField(default=False)
    # MFA encryption data
    mfa_secret_ciphertext = models.BinaryField(null=True, blank=True)
    mfa_secret_nonce = models.BinaryField(null=True, blank=True)
    mfa_secret_tag = models.BinaryField(null=True, blank=True)
    mfa_enrolled_at = models.DateTimeField(null=True, blank=True)
    failed_login_attempts = models.IntegerField(default=0)
    last_failed_login_at = models.DateTimeField(null=True, blank=True)
    # ✅ New field for profile image
    profile_image = models.ImageField(upload_to=user_profile_image_path, null=True, blank=True)

    def __str__(self):
        return f"profile:{self.user.username}"

class RecoveryCode(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="recovery_codes")
    code_hash = models.CharField(max_length=255)
    used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

class MFAToken(models.Model):
    """DB-backed short-lived challenge token for MFA step"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="mfa_tokens")
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"mfa-challenge:{self.user_id}:{self.token}"
