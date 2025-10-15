from django.contrib import admin
from .models import FileShare

@admin.register(FileShare)
class FileShareAdmin(admin.ModelAdmin):
    list_display = ("file", "owner", "permission", "expires_at", "revoked")
    list_filter = ("permission", "revoked")
