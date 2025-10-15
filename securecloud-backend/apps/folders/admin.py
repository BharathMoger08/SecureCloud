# apps/folders/admin.py
from django.contrib import admin
from .models import Folder

@admin.register(Folder)
class FolderAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "path", "is_deleted", "updated_at")
    search_fields = ("name", "user__username", "path")
