from rest_framework import status, viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.conf import settings
from django.utils.crypto import salted_hmac
from django.core.mail import send_mail
from django.http import FileResponse
from apps.files.models import File
from .models import FileShare
import datetime
import os


class FileShareViewSet(viewsets.ViewSet):
    """
    Handles creating, accessing, downloading, and revoking shared file links.
    Supports both private and public sharing.
    """

    permission_classes = [permissions.IsAuthenticated]  # default for most actions

    @action(detail=True, methods=["post"], url_path="share")
    def create_share(self, request, pk=None):
        """
        Create a shareable link for a file.
        Params:
        - permission: 'view' or 'edit'
        - expires_in_minutes: optional (default 60)
        - shared_with_user_id: optional (for private sharing)
        - is_public: optional (True/False)
        """
        file = get_object_or_404(File.objects.filter(user=request.user), pk=pk)

        permission = request.data.get("permission", "view")
        expires_in = int(request.data.get("expires_in_minutes", 60))
        shared_with_user_id = request.data.get("shared_with_user_id")
        is_public = request.data.get("is_public", False)

        shared_with = None
        if shared_with_user_id:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            shared_with = get_object_or_404(User, id=shared_with_user_id)

        expires_at = timezone.now() + datetime.timedelta(minutes=expires_in)
        data = f"{file.id}:{request.user.id}:{permission}:{expires_at}"
        token = salted_hmac("file-share", data, settings.SECRET_KEY).hexdigest()

        share = FileShare.objects.create(
            file=file,
            owner=request.user,
            shared_with=shared_with,
            permission=permission,
            token=token,
            expires_at=expires_at,
            is_public=is_public,
        )

        # ✅ Dynamic URL for API base
        share_url = request.build_absolute_uri(f"/api/share/access/{token}/")

        # ✅ Email if shared with a specific user
        if shared_with:
            subject = f"📤 {request.user.email} shared a file with you"
            message = (
                f"Hello {shared_with.email},\n\n"
                f"{request.user.email} has shared a file with you.\n"
                f"File: {file.file_name}\n"
                f"Permission: {permission}\n"
                f"Expires at: {expires_at.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                f"Access it here:\n{share_url}\n\n"
                f"— SecureCloud Team"
            )
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [shared_with.email],
                fail_silently=True,
            )

        return Response({
            "share_id": str(share.id),
            "file": file.file_name,
            "permission": share.permission,
            "expires_at": share.expires_at,
            "is_public": share.is_public,
            "share_url": share_url
        }, status=status.HTTP_201_CREATED)

    # ✅ Publicly accessible — no login required
    @action(
        detail=False,
        methods=["get"],
        url_path="access/(?P<token>[^/.]+)",
        permission_classes=[permissions.AllowAny]
    )
    def access_shared_file(self, request, token=None):
        """
        Access or automatically download a shared file via token.
        Public links require no login; private links validate user.
        """
        share = get_object_or_404(FileShare, token=token)

        if not share.is_valid():
            return Response({"detail": "This link has expired or been revoked."}, status=403)

        # If not public, ensure the correct user is accessing
        if not share.is_public:
            if share.shared_with:
                if not request.user.is_authenticated or share.shared_with != request.user:
                    return Response({"detail": "You are not authorized to access this file."}, status=403)
            else:
                return Response({"detail": "Private link requires authentication."}, status=403)

        file_obj = share.file
        file_path = file_obj.encrypted_file.path

        if not os.path.exists(file_path):
            return Response({"detail": "File not found on server."}, status=404)

        # ✅ Auto-download on access
        return FileResponse(open(file_path, "rb"), as_attachment=True, filename=file_obj.file_name)

    # ✅ Also public — same permission logic
    @action(
        detail=False,
        methods=["get"],
        url_path="download/(?P<token>[^/.]+)",
        permission_classes=[permissions.AllowAny]
    )
    def download_shared_file(self, request, token=None):
        """
        Download a shared file using token (supports public or private).
        """
        share = get_object_or_404(FileShare, token=token)

        if not share.is_valid():
            return Response({"detail": "This link has expired or been revoked."}, status=403)

        # Permission check
        if not share.is_public:
            if share.shared_with:
                if not request.user.is_authenticated or share.shared_with != request.user:
                    return Response({"detail": "You are not authorized to download this file."}, status=403)
            else:
                return Response({"detail": "Private link requires authentication."}, status=403)

        file_obj = share.file
        file_path = file_obj.encrypted_file.path

        if not os.path.exists(file_path):
            return Response({"detail": "File not found on server."}, status=404)

        # ✅ Return downloadable response
        return FileResponse(open(file_path, "rb"), as_attachment=True, filename=file_obj.file_name)

    @action(detail=True, methods=["post"], url_path="revoke")
    def revoke_share(self, request, pk=None):
        """
        Revoke a share link (owner only).
        """
        share = get_object_or_404(FileShare, pk=pk, owner=request.user)
        share.revoked = True
        share.save()
        return Response({"detail": "Share link revoked successfully."}, status=200)
