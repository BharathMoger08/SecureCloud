# apps/users/urls.py
from django.urls import path
from .views import (
    RegisterView, LoginView, MFAVerifyView,
    EnrollMfaView, VerifyEnrollView, DisableMfaView,
    UserProfileView, ProfileImageUploadView,ChangePasswordView
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("login/mfa/", MFAVerifyView.as_view(), name="auth-login-mfa"),
    path("mfa/enroll/", EnrollMfaView.as_view(), name="auth-mfa-enroll"),
    path("mfa/verify-enroll/", VerifyEnrollView.as_view(), name="auth-mfa-verify-enroll"),
    path("mfa/disable/", DisableMfaView.as_view(), name="auth-mfa-disable"),
    
    # ✅ New Endpoints
    path("profile/", UserProfileView.as_view(), name="user-profile"),
    path("profile/image/", ProfileImageUploadView.as_view(), name="user-profile-image"),
    path("change-password/", ChangePasswordView.as_view(), name="auth-change-password"),  # ✅ new

]
