import os
import base64
from datetime import timedelta
from pathlib import Path
import environ

# -----------------------------
# Base Directory & Env setup
# -----------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
env = environ.Env(DEBUG=(bool, False))
environ.Env.read_env(os.path.join(BASE_DIR, ".env"))

SECRET_KEY = env("DJANGO_SECRET_KEY")
DEBUG = env("DEBUG")
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=[])

# -----------------------------
# Installed Apps
# -----------------------------
INSTALLED_APPS = [
    "corsheaders",
    # Django defaults
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Third-party
    "rest_framework",

    # Local apps
    "apps.users",
    "apps.files",
    "apps.folders",
    "apps.sharing",
    "apps.activity",
    "apps.core",
]

# -----------------------------
# Middleware
# -----------------------------
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
]

ROOT_URLCONF = "securecloud.urls"

# -----------------------------
# Templates (required for admin)
# -----------------------------
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],  # Optional: your custom templates folder
        "APP_DIRS": True,                  # Look for templates inside apps
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# -----------------------------
# WSGI / ASGI
# -----------------------------
WSGI_APPLICATION = "securecloud.wsgi.application"
ASGI_APPLICATION = "securecloud.asgi.application"

# -----------------------------
# Database
# -----------------------------
DATABASES = {
    "default": env.db("DATABASE_URL", default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}")
}

# -----------------------------
# Password validators
# -----------------------------
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# -----------------------------
# Internationalization
# -----------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

# -----------------------------
# Static & Media files
# -----------------------------
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]  # optional
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# -----------------------------
# DRF + JWT Config
# -----------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
}

JWT_ACCESS_LIFETIME_SECONDS = int(env("JWT_ACCESS_LIFETIME_SECONDS", default=900))
JWT_REFRESH_LIFETIME_DAYS = int(env("JWT_REFRESH_LIFETIME_DAYS", default=7))

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(seconds=JWT_ACCESS_LIFETIME_SECONDS),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=JWT_REFRESH_LIFETIME_DAYS),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
}

# -----------------------------
# Server Master Key (Base64)
# -----------------------------
_SERVER_MASTER_KEY_B64 = env("SERVER_MASTER_KEY_BASE64")
SERVER_MASTER_KEY = base64.b64decode(_SERVER_MASTER_KEY_B64)

CORS_ALLOW_CREDENTIALS = True
# -----------------------------
# CORS Settings
# -----------------------------
CORS_ALLOWED_ORIGINS = [
    "http://localhost:8080",  # 👈 Frontend (local dev)
    "http://localhost:3000",  # 👈 Frontend (local dev)
    "http://localhost:5500",  # 👈 Frontend (local dev)
]


# ==========================
# EMAIL CONFIGURATION (REAL)
# ==========================
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USE_TLS = True

# 👇 Replace with your actual email
EMAIL_HOST_USER = "bharathmoger123@gmail.com"
EMAIL_HOST_PASSWORD = "ymid uyky jpem vobs"  # ⚠️ Use App Password, NOT your Gmail login
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER
