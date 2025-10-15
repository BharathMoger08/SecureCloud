# apps/users/admin.py
from django.contrib import admin
from .models import UserProfile, RecoveryCode, MFAToken
from django.contrib.auth.models import User

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "mfa_enabled", "mfa_enrolled_at", "failed_login_attempts")

@admin.register(RecoveryCode)
class RecoveryCodeAdmin(admin.ModelAdmin):
    list_display = ("user", "used", "created_at")
    readonly_fields = ("code_hash",)

@admin.register(MFAToken)
class MFATokenAdmin(admin.ModelAdmin):
    list_display = ("user", "token", "expires_at", "used", "created_at")
