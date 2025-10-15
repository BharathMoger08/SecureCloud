# apps/users/views.py
from rest_framework import status, permissions,generics
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth import authenticate
from django.utils import timezone
from django.conf import settings
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from datetime import datetime
from .serializers import (
    RegisterSerializer, LoginSerializer, MFAVerifySerializer,
    EnrollMfaSerializer, VerifyEnrollSerializer,
    UserProfileSerializer, ProfileImageUploadSerializer
)
import base64
from .models import UserProfile, RecoveryCode, MFAToken
from . import services
from django.contrib.auth.hashers import make_password
from django.db import transaction
from django.shortcuts import get_object_or_404

from django.utils import timezone

# Helper: issue tokens
def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {"access": str(refresh.access_token), "refresh": str(refresh)}

class RegisterView(APIView):
    permission_classes = (permissions.AllowAny,)
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        # Log activity if you have activity app (omitted for brevity)
        return Response({"id": user.id, "email": user.email}, status=status.HTTP_201_CREATED)

class LoginView(APIView):
    permission_classes = (permissions.AllowAny,)
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"detail": "invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
        user_obj = authenticate(username=user.username, password=password)
        if not user_obj:
            # increment failed attempts
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.failed_login_attempts += 1
            profile.last_failed_login_at = timezone.now()
            profile.save()
            return Response({"detail": "invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
        # success credentials
        profile, _ = UserProfile.objects.get_or_create(user=user_obj)
        if not profile.mfa_enabled:
            tokens = get_tokens_for_user(user_obj)
            return Response(tokens)
        # MFA enabled -> create challenge
        mfa_token = services.create_mfa_token(user_obj)
        return Response({
            "mfa_required": True,
            "mfa_token": str(mfa_token.token),
            "expires_at": mfa_token.expires_at.isoformat()
        }, status=status.HTTP_200_OK)


class MFAVerifyView(APIView):
    permission_classes = (permissions.AllowAny,)
    def post(self, request):
        serializer = MFAVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token_uuid = serializer.validated_data["mfa_token"]
        totp_code = serializer.validated_data.get("totp_code")
        recovery_code = serializer.validated_data.get("recovery_code")

        try:
            mfa_token = MFAToken.objects.get(token=token_uuid, used=False)
        except MFAToken.DoesNotExist:
            return Response({"detail": "Invalid or expired mfa token"}, status=status.HTTP_401_UNAUTHORIZED)
        print("DEBUG - mfa_token.expires_at:", mfa_token.expires_at)
        print("DEBUG - timezone.now():", timezone.now())
        if mfa_token.expires_at < timezone.now():
            return Response({"detail": "MFA token expired"}, status=status.HTTP_401_UNAUTHORIZED)

        user = mfa_token.user
        profile = user.profile

        # If recovery_code present:
        if recovery_code:
            ok = services.verify_and_mark_recovery_code(user, recovery_code)
            if not ok:
                return Response({"detail": "Invalid recovery code"}, status=status.HTTP_401_UNAUTHORIZED)
            # success
            mfa_token.used = True
            mfa_token.save()
            tokens = get_tokens_for_user(user)
            return Response(tokens)

        # else require totp
        if not totp_code:
            return Response({"detail": "totp_code required"}, status=status.HTTP_400_BAD_REQUEST)
        # decrypt secret
        if not profile.mfa_secret_ciphertext or not profile.mfa_secret_nonce:
            return Response({"detail": "MFA not properly configured"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            secret = services.decrypt_secret(
                base64.b64encode(profile.mfa_secret_ciphertext).decode(),
                base64.b64encode(profile.mfa_secret_nonce).decode()
            )
        except Exception as e:
            print("DEBUG decrypt error:", repr(e))
            return Response({"detail": "Unable to decrypt secret"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


        ok = services.verify_totp_code(secret, totp_code)
        if not ok:
            profile.failed_login_attempts += 1
            profile.last_failed_login_at = timezone.now()
            profile.save()
            return Response({"detail": "Invalid TOTP"}, status=status.HTTP_401_UNAUTHORIZED)

        # success
        mfa_token.used = True
        mfa_token.save()
        profile.failed_login_attempts = 0
        profile.save()
        tokens = get_tokens_for_user(user)
        return Response(tokens)

# ---------------- MFA ENROLL ----------------
class EnrollMfaView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        user = request.user
        profile, _ = UserProfile.objects.get_or_create(user=user)

        # inside EnrollMfaView.post()
        secret = services.generate_totp_secret()
        enc = services.encrypt_secret(secret)

        # convert Base64 → bytes for BinaryField
        profile.mfa_secret_ciphertext = base64.b64decode(enc["ciphertext"])
        profile.mfa_secret_nonce = base64.b64decode(enc["nonce"])
        profile.mfa_enabled = False
        profile.save()


        # Recovery codes
        plain_codes, hashed_codes = services.generate_recovery_codes()
        RecoveryCode.objects.filter(user=user).delete()
        RecoveryCode.objects.bulk_create(
            [RecoveryCode(user=user, code_hash=h) for h in hashed_codes]
        )

        uri = services.provisioning_uri(secret, account_name=user.email, issuer_name="SecureCloud")
        qr = services.get_qr_data_url(uri)

        return Response({
            "provisioning_uri": uri,
            "qr_code_data_url": qr,
            "recovery_codes": plain_codes
        })


# ---------------- VERIFY ENROLL ----------------
class VerifyEnrollView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        totp_code = request.data.get("totp_code")
        user = request.user
        profile, _ = UserProfile.objects.get_or_create(user=user)

        if not profile.mfa_secret_ciphertext or not profile.mfa_secret_nonce:
            return Response({"detail": "No enrollment in progress"}, status=400)

        try:
            secret = services.decrypt_secret(
                base64.b64encode(profile.mfa_secret_ciphertext).decode(),
                base64.b64encode(profile.mfa_secret_nonce).decode()
            )
        except Exception as e:
            print("DEBUG decrypt error:", repr(e))
            return Response({"detail": "Unable to decrypt secret"}, status=500)


        if not services.verify_totp_code(secret, totp_code):
            return Response({"detail": "Invalid TOTP"}, status=400)

        profile.mfa_enabled = True
        profile.mfa_enrolled_at = timezone.now()
        profile.save()
        return Response({"mfa_enabled": True, "mfa_enrolled_at": profile.mfa_enrolled_at})


# ---------------- DISABLE MFA ----------------
class DisableMfaView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        user = request.user
        password = request.data.get("password")
        totp = request.data.get("totp_code")
        recovery = request.data.get("recovery_code")

        if not password:
            return Response({"detail": "password required"}, status=400)
        if not user.check_password(password):
            return Response({"detail": "invalid password"}, status=401)

        profile, _ = UserProfile.objects.get_or_create(user=user)

        if profile.mfa_enabled:
            if totp:
                try:
                    secret = services.decrypt_secret(
                        base64.b64encode(profile.mfa_secret_ciphertext).decode(),
                        base64.b64encode(profile.mfa_secret_nonce).decode()
                    )
                except Exception as e:
                    print("DEBUG decrypt error:", repr(e))
                    return Response({"detail": "unable to decrypt secret"}, status=500)


                if not services.verify_totp_code(secret, totp):
                    return Response({"detail": "invalid totp"}, status=401)

            elif recovery:
                ok = services.verify_and_mark_recovery_code(user, recovery)
                if not ok:
                    return Response({"detail": "invalid recovery code"}, status=401)
            else:
                return Response({"detail": "provide totp_code or recovery_code"}, status=400)

        profile.mfa_enabled = False
        profile.mfa_secret_ciphertext = None
        profile.mfa_secret_nonce = None
        profile.mfa_enrolled_at = None
        profile.save()
        RecoveryCode.objects.filter(user=user).delete()

        return Response({"mfa_enabled": False})


class UserProfileView(generics.RetrieveAPIView):
    """Get the authenticated user's profile"""
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserProfileSerializer

    def get_object(self):
        profile, _ = UserProfile.objects.get_or_create(user=self.request.user)
        return profile
    
class ChangePasswordView(APIView):
    """
    Allow authenticated users to change their password.
    Requires current password verification.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        old_password = request.data.get("old_password")
        new_password = request.data.get("new_password")

        if not old_password or not new_password:
            return Response({"detail": "Both old_password and new_password are required."}, status=400)

        # Verify old password
        if not user.check_password(old_password):
            return Response({"detail": "Invalid current password"}, status=401)

        # Prevent reusing same password
        if old_password == new_password:
            return Response({"detail": "New password cannot be the same as old password."}, status=400)

        # Update password
        user.set_password(new_password)
        user.save()

        return Response({"detail": "Password updated successfully"}, status=200)



class ProfileImageUploadView(generics.UpdateAPIView):
    """Upload or update profile image"""
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ProfileImageUploadSerializer

    def get_object(self):
        profile, _ = UserProfile.objects.get_or_create(user=self.request.user)
        return profile