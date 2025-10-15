# apps/activity/urls.py
from django.urls import path
from .views import UserActivityListView

urlpatterns = [
    path('activity/', UserActivityListView.as_view(), name='user-activity'),
]
