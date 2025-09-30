from pathlib import Path
import os
from dotenv import load_dotenv, find_dotenv
from logging.handlers import RotatingFileHandler


load_dotenv(find_dotenv())

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.getenv("SECRET_KEY", "dev-key")
DEBUG = os.getenv("DJANGO_DEBUG", "False").lower() == "true"
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "*").split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "users",
    "tasks",
    "drf_spectacular",
    "google",# DOCS: OpenAPI/Swagger
]


# Dev email:
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
DEFAULT_FROM_EMAIL = "no-reply@todo.local"


# LOG: make sure the logs directory exists
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)
USE_TZ = True
TIME_ZONE = "UTC"

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",

        # ek unique location name (multiple locmem caches distinguish karne ke liye)
        "LOCATION": "todoapi-local",

        # optional prefix, taake key collisions avoid ho sakti hain
        "KEY_PREFIX": "todoapi",
    }
}


MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "todo_backend.middleware.APICallLoggingMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "todo_backend.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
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

WSGI_APPLICATION = "todo_backend.wsgi.application"
ASGI_APPLICATION = "todo_backend.asgi.application"


import os, sys

IS_TEST = any(arg in sys.argv for arg in ("test", "pytest"))

DB_NAME = os.getenv("PG_NAME") or os.getenv("DB_NAME", "todo_backend")
DB_USER = os.getenv("PG_USER", os.getenv("DB_USER", "postgres"))
DB_PASSWORD = os.getenv("PG_PASSWORD", os.getenv("DB_PASSWORD", "postgres"))
DB_HOST = os.getenv("PG_HOST", os.getenv("DB_HOST", "127.0.0.1"))
DB_PORT = os.getenv("PG_PORT", os.getenv("DB_PORT", "5432"))

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": DB_NAME,
        "USER": DB_USER,
        "PASSWORD": DB_PASSWORD,
        "HOST": DB_HOST,
        "PORT": DB_PORT,

        "CONN_MAX_AGE": 0 if IS_TEST else 60
    },

        # Important for tests: let Django manage the test DB name and
        # use a privileged role to create/drop it and connect to maintenance DB.
    "test": {
        # Let Django pick test_<NAME>; avoids clashes and surprises.
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "test_db",
        # Use a role that can connect to the 'postgres' maintenance DB
        # and has CREATEDB/DROPDB permissions.
        "USER": os.getenv("TEST_DB_USER", "test_user"),
        "PASSWORD": os.getenv("TEST_DB_PASSWORD", "test_pass"),
        "HOST": DB_HOST,
        "PORT": DB_PORT,
        "CONN_MAX_AGE": 0 if IS_TEST else 60,

    },
    # Ensure no persistent connections in tests


}
if "test" in sys.argv:
    DATABASES["default"] = DATABASES["test"]

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Use a test runner that force-closes DB connections before teardown
TEST_RUNNER = "todo_backend.test_runner.PostgresSafeTestRunner"

LANGUAGE_CODE = "en-us"
USE_I18N = True

STATIC_URL = "static/"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "users.auth.JWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
"DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",  # DOCS: OpenAPI generator
}

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend" if DEBUG else "django.core.mail.backends.smtp.EmailBackend"
EMAIL_FROM = os.getenv("EMAIL_FROM", "no-reply@example.com")
GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "")
GOOGLE_SECRET_ID = os.environ.get("GOOGLE_SECRET_ID", "")


from datetime import timedelta
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=1),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=30),
}

# JWT settings
JWT_ISSUER = "todo-api"
JWT_AUDIENCE = "todo-clients"
JWT_ALG = "HS256"
JWT_ACCESS_TTL_SECONDS = 3600
JWT_EMAIL_VERIFY_TTL_SECONDS = 3600 * 24
JWT_PWD_RESET_TTL_SECONDS = 3600


# DOCS: OpenAPI/Swagger settings (JWT Bearer across the board)
SPECTACULAR_SETTINGS = {
    "TITLE": "To‑Do API",
    "DESCRIPTION": "Django/DRF backend with JWT auth, tasks, users, reports, and attachments.",
    "VERSION": "1.0.0",
    "SERVERS": [{"url": "http://localhost:8000", "description": "Local"}],
    "COMPONENTS": {
        "securitySchemes": {
            "bearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
        }
    },
    "SECURITY": [{"bearerAuth": []}],  # apply Bearer JWT to all operations by default
    "SCHEMA_PATH_PREFIX": "/api/",
    "COMPONENT_SPLIT_REQUEST": True,# only document API routes
}




BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json": {
            "format": "%(message)s"
        },
    },
    "handlers": {
        "api_file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": os.path.join(LOG_DIR, "api_calls.log"),
            "maxBytes": 10 * 1024 * 1024,  # 10 MB
            "backupCount": 5,
            "encoding": "utf-8",
            "formatter": "json",
        },
    },
    "loggers": {
        "api.calls": {
            "handlers": ["api_file"],
            "level": "INFO",
            "propagate": False,
        },
    },
}


