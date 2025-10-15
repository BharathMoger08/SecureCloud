# apps/files/views.py
import os
import uuid
from django.conf import settings
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from .models import File, FileVersion
from .serializers import FileSerializer
from apps.folders.models import Folder
from apps.activity.models import Activity
from apps.core.utils_file_crypto import (
    encrypt_file_on_disk,
    decrypt_file_to_bytes,
    sha256_checksum_bytes,
)



class IsOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.user_id == request.user.id


class FileViewSet(viewsets.GenericViewSet):
    serializer_class = FileSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    parser_classes = (MultiPartParser, FormParser, JSONParser)

    def get_queryset(self):
        """Default queryset excludes deleted files."""
        return File.objects.filter(user=self.request.user, is_deleted=False)

    def get_all_queryset(self):
        """Helper for accessing all files (including deleted)."""
        return File.objects.filter(user=self.request.user)

    # -------------------------------
    # LIST FILES
    # -------------------------------
    def list(self, request):
        folder_id = request.query_params.get("folder")
        qs = self.get_queryset()
        if folder_id:
            qs = qs.filter(folder__id=folder_id)
        serializer = FileSerializer(qs, many=True)
        return Response(serializer.data)

    # -------------------------------
    # RETRIEVE FILE DETAILS
    # -------------------------------
    def retrieve(self, request, pk=None):
        obj = get_object_or_404(self.get_all_queryset(), pk=pk)
        serializer = FileSerializer(obj)
        return Response(serializer.data)

    # -------------------------------
    # FILE UPLOAD
    # -------------------------------
    @action(detail=False, methods=["post"], url_path="upload")
    def upload(self, request):
        uploaded = request.FILES.get("file")
        if not uploaded:
            return Response({"detail": "file is required"}, status=400)

        folder_id = request.data.get("folder")
        folder = None
        if folder_id:
            folder = get_object_or_404(Folder, id=folder_id, user=request.user, is_deleted=False)

        tmp_name = f"tmp_{uuid.uuid4().hex}"
        tmp_path = os.path.join(settings.MEDIA_ROOT, "tmp", tmp_name)
        os.makedirs(os.path.dirname(tmp_path), exist_ok=True)
        with open(tmp_path, "wb") as f:
            for chunk in uploaded.chunks():
                f.write(chunk)

        storage_uuid = uuid.uuid4().hex + ".bin"
        dest_path = os.path.join(settings.MEDIA_ROOT, "encrypted", str(request.user.id), storage_uuid)
        enc_meta = encrypt_file_on_disk(tmp_path, dest_path)

        fobj = File.objects.create(
            user=request.user,
            folder=folder,
            file_name=uploaded.name,
            storage_name=storage_uuid,
            encrypted_file=f"encrypted/{request.user.id}/{storage_uuid}",
            original_checksum=enc_meta["original_checksum"],
            current_checksum=enc_meta["original_checksum"],
            size=uploaded.size,
            version=1,
        )

        FileVersion.objects.create(
            file=fobj,
            version_number=1,
            storage_name=storage_uuid,
            encrypted_size=enc_meta["encrypted_size"],
            checksum=enc_meta["original_checksum"],
            nonce_b64=enc_meta["nonce_b64"],
        )

        Activity.objects.create(
            user=request.user,
            action_type="upload",
            target_type="file",
            target_id=str(fobj.id),
            detail={"file_name": uploaded.name},
        )

        try:
            os.remove(tmp_path)
        except Exception:
            pass

        return Response(FileSerializer(fobj).data, status=201)

    # -------------------------------
    # EDIT / NEW VERSION
    # -------------------------------
    @action(detail=True, methods=["post"], url_path="edit")
    def edit(self, request, pk=None):
        fobj = get_object_or_404(self.get_queryset(), pk=pk)
        uploaded = request.FILES.get("file")
        if not uploaded:
            return Response({"detail": "file required"}, status=400)

        tmp_name = f"tmp_{uuid.uuid4().hex}"
        tmp_path = os.path.join(settings.MEDIA_ROOT, "tmp", tmp_name)
        os.makedirs(os.path.dirname(tmp_path), exist_ok=True)
        with open(tmp_path, "wb") as f:
            for chunk in uploaded.chunks():
                f.write(chunk)

        storage_uuid = uuid.uuid4().hex + ".bin"
        dest_path = os.path.join(settings.MEDIA_ROOT, "encrypted", str(request.user.id), storage_uuid)
        enc_meta = encrypt_file_on_disk(tmp_path, dest_path)

        new_version = fobj.version + 1
        FileVersion.objects.create(
            file=fobj,
            version_number=new_version,
            storage_name=storage_uuid,
            encrypted_size=enc_meta["encrypted_size"],
            checksum=enc_meta["original_checksum"],
            nonce_b64=enc_meta["nonce_b64"],
        )

        fobj.storage_name = storage_uuid
        fobj.encrypted_file = f"encrypted/{request.user.id}/{storage_uuid}"
        fobj.current_checksum = enc_meta["original_checksum"]
        fobj.size = uploaded.size
        fobj.version = new_version
        fobj.updated_at = timezone.now()
        fobj.save()

        Activity.objects.create(
            user=request.user,
            action_type="edit",
            target_type="file",
            target_id=str(fobj.id),
            detail={"file_name": fobj.file_name, "version": new_version},
        )

        try:
            os.remove(tmp_path)
        except Exception:
            pass

        return Response(FileSerializer(fobj).data, status=200)


    # -------------------------------
    # UPDATE TEXT CONTENT
    # -------------------------------
    @action(detail=True, methods=["post"], url_path="update")
    def update_text(self, request, pk=None):
        """
        Overwrites the file with new text content provided in request.data["content"].
        Encrypts and replaces existing file, increments version, logs activity.
        Accepts either FormData or JSON.
        """
        fobj = get_object_or_404(self.get_queryset(), pk=pk)
        new_content = request.data.get("content")
        if new_content is None:
            return Response({"detail": "content is required"}, status=400)

        # Convert string content to bytes
        content_bytes = new_content.encode("utf-8")

        # Create temporary file
        tmp_name = f"tmp_{uuid.uuid4().hex}.txt"
        tmp_path = os.path.join(settings.MEDIA_ROOT, "tmp", tmp_name)
        os.makedirs(os.path.dirname(tmp_path), exist_ok=True)
        with open(tmp_path, "wb") as f:
            f.write(content_bytes)

        # Encrypt new content
        storage_uuid = uuid.uuid4().hex + ".bin"
        dest_path = os.path.join(settings.MEDIA_ROOT, "encrypted", str(request.user.id), storage_uuid)
        enc_meta = encrypt_file_on_disk(tmp_path, dest_path)

        # Update file record
        new_version = fobj.version + 1
        FileVersion.objects.create(
            file=fobj,
            version_number=new_version,
            storage_name=storage_uuid,
            encrypted_size=enc_meta["encrypted_size"],
            checksum=enc_meta["original_checksum"],
            nonce_b64=enc_meta["nonce_b64"],
        )

        fobj.storage_name = storage_uuid
        fobj.encrypted_file = f"encrypted/{request.user.id}/{storage_uuid}"
        fobj.current_checksum = enc_meta["original_checksum"]
        fobj.size = len(content_bytes)
        fobj.version = new_version
        fobj.updated_at = timezone.now()
        fobj.save()

        Activity.objects.create(
            user=request.user,
            action_type="update_text",
            target_type="file",
            target_id=str(fobj.id),
            detail={
                "file_name": fobj.file_name,
                "version": new_version,
                "bytes": len(content_bytes)
            },
        )

        # Clean up temp file
        try:
            os.remove(tmp_path)
        except Exception:
            pass

        return Response({
            "detail": "File content updated successfully.",
            "file_id": fobj.id,
            "version": new_version,
            "checksum": fobj.current_checksum,
        }, status=200)

    # -------------------------------
    # DOWNLOAD (Decrypt)
    # -------------------------------
    @action(detail=True, methods=["get"], url_path="download")
    def download(self, request, pk=None):
        fobj = get_object_or_404(self.get_all_queryset(), pk=pk)

        enc_path = os.path.join(
            settings.MEDIA_ROOT,
            fobj.encrypted_file.name if hasattr(fobj.encrypted_file, "name") else fobj.encrypted_file,
        )

        latest_version = fobj.versions.first()
        nonce_b64 = latest_version.nonce_b64 if latest_version else None
        if not nonce_b64:
            return Response({"detail": "Integrity check failed (missing nonce)"}, status=500)

        try:
            plaintext = decrypt_file_to_bytes(enc_path, nonce_b64)
        except Exception as e:
            return Response({"detail": f"Decryption error: {str(e)}"}, status=500)

        computed = sha256_checksum_bytes(plaintext)
        if computed != fobj.current_checksum:
            return Response({"detail": "Integrity mismatch"}, status=500)

        response = HttpResponse(plaintext, content_type="application/octet-stream")
        response["Content-Disposition"] = f'attachment; filename="{fobj.file_name}"'
        Activity.objects.create(
            user=request.user,
            action_type="download",
            target_type="file",
            target_id=str(fobj.id),
        )
        return response

    # -------------------------------
    # RENAME FILE
    # -------------------------------
    @action(detail=True, methods=["post"], url_path="rename")
    def rename(self, request, pk=None):
        fobj = get_object_or_404(self.get_all_queryset(), id=pk, user=request.user)
        new_name = request.data.get("new_name")
        if not new_name:
            return Response({"detail": "new_name required"}, status=400)
        old_name = fobj.file_name
        fobj.file_name = new_name
        fobj.save(update_fields=["file_name", "updated_at"])
        Activity.objects.create(
            user=request.user,
            action_type="rename",
            target_type="file",
            target_id=str(fobj.id),
            detail={"old_name": old_name, "new_name": new_name},
        )
        return Response({"detail": f"Renamed from {old_name} to {new_name}"}, status=200)

    # -------------------------------
    # MOVE TO TRASH
    # -------------------------------
    @action(detail=True, methods=["post"], url_path="trash")
    def move_to_trash(self, request, pk=None):
        fobj = get_object_or_404(File, id=pk, user=request.user)
        fobj.is_deleted = True
        fobj.save(update_fields=["is_deleted", "updated_at"])
        Activity.objects.create(user=request.user, action_type="trash",
                                target_type="file", target_id=str(fobj.id))
        return Response({"detail": "File moved to trash"}, status=200)

    # -------------------------------
    # LIST TRASHED FILES
    # -------------------------------
    @action(detail=False, methods=["get"], url_path="trashed")
    def trashed_files(self, request):
        qs = File.objects.filter(user=request.user, is_deleted=True)
        serializer = FileSerializer(qs, many=True)
        return Response(serializer.data)

    # -------------------------------
    # RESTORE FILE
    # -------------------------------
    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, pk=None):
        fobj = get_object_or_404(File, id=pk, user=request.user, is_deleted=True)
        fobj.is_deleted = False
        fobj.save(update_fields=["is_deleted", "updated_at"])
        Activity.objects.create(user=request.user, action_type="restore",
                                target_type="file", target_id=str(fobj.id))
        return Response({"detail": "File restored successfully"}, status=200)

    # -------------------------------
    # SEARCH FILES
    # -------------------------------
    @action(detail=False, methods=["get"], url_path="search")
    def search_files(self, request):
        q = request.query_params.get("q", "")
        qs = File.objects.filter(user=request.user, is_deleted=False, file_name__icontains=q)
        serializer = FileSerializer(qs, many=True)
        return Response(serializer.data)

# -------------------------------
# VERIFY INTEGRITY (Fixed)
# -------------------------------
    @action(detail=True, methods=["get"], url_path="verify")
    def verify_integrity(self, request, pk=None):
        """
        Verifies if the current file content matches its stored checksum.
        Detects tampering if file content is altered outside the system.
        """
        fobj = get_object_or_404(self.get_all_queryset(), pk=pk)

        # Use the actual latest version that matches current file storage_name
        version = fobj.versions.filter(storage_name=fobj.storage_name).first()
        if not version:
            return Response({
                "status": "error",
                "verified": False,
                "message": "Missing version record for current file."
            }, status=404)

        nonce_b64 = version.nonce_b64
        enc_path = os.path.join(
            settings.MEDIA_ROOT,
            fobj.encrypted_file.name if hasattr(fobj.encrypted_file, "name") else fobj.encrypted_file
        )

        if not os.path.exists(enc_path):
            Activity.objects.create(
                user=request.user,
                action_type="verify",
                target_type="file",
                target_id=str(fobj.id),
                status="missing"
            )
            return Response({
                "status": "error",
                "verified": False,
                "message": "Encrypted file missing from storage.",
                "expected_checksum": fobj.current_checksum,
                "computed_checksum": None
            }, status=404)

        try:
            plaintext = decrypt_file_to_bytes(enc_path, nonce_b64)
            computed_checksum = sha256_checksum_bytes(plaintext)
        except Exception as e:
            Activity.objects.create(
                user=request.user,
                action_type="verify",
                target_type="file",
                target_id=str(fobj.id),
                status="error",
                detail={"error": str(e)}
            )
            return Response({
                "status": "tampered",
                "verified": False,
                "message": f"File cannot be decrypted (possible tampering).",
                "expected_checksum": fobj.current_checksum,
                "computed_checksum": None
            }, status=500)

        # Compare checksums
        if computed_checksum == fobj.current_checksum:
            Activity.objects.create(
                user=request.user,
                action_type="verify",
                target_type="file",
                target_id=str(fobj.id),
                status="ok"
            )
            return Response({
                "status": "ok",
                "verified": True,
                "message": "File integrity verified successfully.",
                "expected_checksum": fobj.current_checksum,
                "computed_checksum": computed_checksum
            }, status=200)
        else:
            Activity.objects.create(
                user=request.user,
                action_type="verify",
                target_type="file",
                target_id=str(fobj.id),
                status="tampered"
            )
            return Response({
                "status": "tampered",
                "verified": False,
                "message": "File content tampered! Checksum mismatch detected.",
                "expected_checksum": fobj.current_checksum,
                "computed_checksum": computed_checksum
            }, status=409)
        
    @action(detail=True, methods=["get"], url_path="compare")
    def compare_versions(self, request, pk=None):
        """
        Compare two versions of a file by version numbers.
        Example: /api/files/<file_id>/compare/?v1=3&v2=5
        """
        fobj = get_object_or_404(File, id=pk, user=request.user)
        v1 = request.query_params.get("v1")
        v2 = request.query_params.get("v2")

        if not v1 or not v2:
            return Response({"detail": "v1 and v2 are required query params"}, status=400)

        ver1 = fobj.versions.filter(version_number=v1).first()
        ver2 = fobj.versions.filter(version_number=v2).first()
        if not ver1 or not ver2:
            return Response({"detail": "One or both versions not found"}, status=404)

        path1 = os.path.join(settings.MEDIA_ROOT, f"encrypted/{fobj.user.id}/{ver1.storage_name}")
        path2 = os.path.join(settings.MEDIA_ROOT, f"encrypted/{fobj.user.id}/{ver2.storage_name}")

        try:
            data1 = decrypt_file_to_bytes(path1, ver1.nonce_b64)
            data2 = decrypt_file_to_bytes(path2, ver2.nonce_b64)
        except Exception as e:
            return Response({"detail": f"Decryption failed: {str(e)}"}, status=500)

        identical = sha256_checksum_bytes(data1) == sha256_checksum_bytes(data2)

        return Response({
            "file_id": str(fobj.id),
            "version_1": int(v1),
            "version_2": int(v2),
            "identical": identical,
            "checksum_v1": ver1.checksum,
            "checksum_v2": ver2.checksum
        })


    # -------------------------------
    # VIEW DECRYPTED CONTENT
    # -------------------------------
    @action(detail=True, methods=["get"], url_path="view")
    def view_content(self, request, pk=None):
        fobj = get_object_or_404(self.get_all_queryset(), pk=pk)
        latest_version = fobj.versions.first()
        nonce_b64 = latest_version.nonce_b64 if latest_version else None
        enc_path = os.path.join(settings.MEDIA_ROOT, fobj.encrypted_file.name if hasattr(fobj.encrypted_file, "name") else fobj.encrypted_file)
        try:
            plaintext = decrypt_file_to_bytes(enc_path, nonce_b64)
            try:
                text = plaintext.decode("utf-8")
            except Exception:
                text = plaintext[:200].decode("utf-8", errors="ignore") + " ..."
            return Response({"file_name": fobj.file_name, "content": text}, status=200)
        except Exception as e:
            return Response({"detail": str(e)}, status=500)

    # -------------------------------
    # DELETE (Permanent if already trashed)
    # -------------------------------
    def destroy(self, request, pk=None):
        fobj = get_object_or_404(self.get_all_queryset(), pk=pk)
        if not fobj.is_deleted:
            # Move to trash (soft delete)
            fobj.is_deleted = True
            fobj.save(update_fields=["is_deleted", "updated_at"])
            Activity.objects.create(user=request.user, action_type="delete",
                                    target_type="file", target_id=str(fobj.id),
                                    detail={"mode": "soft"})
            return Response({"detail": "File moved to trash (soft delete)"}, status=200)
        else:
            # Permanently delete the file
            enc_path = os.path.join(settings.MEDIA_ROOT, fobj.encrypted_file.path)
            try:
                if os.path.exists(enc_path):
                    os.remove(enc_path)
            except Exception:
                pass
            Activity.objects.create(user=request.user, action_type="delete",
                                    target_type="file", target_id=str(fobj.id),
                                    detail={"mode": "permanent"})
            fobj.delete()
            return Response({"detail": "File permanently deleted"}, status=200)
