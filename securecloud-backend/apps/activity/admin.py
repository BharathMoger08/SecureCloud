# apps/activity/admin.py
from django.contrib import admin
from .models import Activity

@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ("user", "action_type", "target_type", "target_id", "status", "created_at")
    search_fields = ("user__username", "action_type", "target_type", "target_id")
