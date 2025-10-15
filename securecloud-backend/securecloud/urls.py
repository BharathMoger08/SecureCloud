# securecloud/urls.py
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("apps.users.urls")),
    path("api/", include("apps.files.urls")),
    path("api/", include("apps.folders.urls")),
    path("api/", include("apps.activity.urls")),
    path("api/", include("apps.sharing.urls")),
]

# ✅ Media serving for dev
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
