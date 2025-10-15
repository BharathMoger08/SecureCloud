# apps/activity/views.py
from rest_framework import generics, permissions
from .models import Activity
from .serializers import ActivitySerializer

class UserActivityListView(generics.ListAPIView):
    serializer_class = ActivitySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return Activity.objects.filter(user=user).order_by('-created_at')
