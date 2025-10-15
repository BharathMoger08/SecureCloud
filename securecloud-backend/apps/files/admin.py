# apps/files/admin.py
from django.contrib import admin
from .models import File, FileVersion

@admin.register(File)
class FileAdmin(admin.ModelAdmin):
    list_display = ("file_name", "user", "version", "size", "is_deleted", "updated_at")
    search_fields = ("file_name", "user__username", "user__email")

@admin.register(FileVersion)
class FileVersionAdmin(admin.ModelAdmin):
    list_display = ("file", "version_number", "storage_name", "created_at")
