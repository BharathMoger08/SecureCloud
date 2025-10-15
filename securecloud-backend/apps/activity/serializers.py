# apps/activity/serializers.py
from rest_framework import serializers
from .models import Activity

class ActivitySerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Activity
        fields = [
            'id',
            'username',
            'action_type',
            'target_type',
            'target_id',
            'detail',
            'status',
            'created_at'
        ]
