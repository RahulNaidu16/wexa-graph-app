"""
Django settings for placement_graph project.

All secrets (Django secret key, CognoDB connection URI/password) are read
from environment variables, never hard-coded. Copy backend/.env.example to
backend/.env and fill in your own CognoDB Cloud instance details.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-insecure-key")
DEBUG = os.environ.get("DJANGO_DEBUG", "True") == "True"

ALLOWED_HOSTS = [
    h.strip()
    for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")
    if h.strip()
]

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    "rest_framework",
    "corsheaders",
    "graphapp",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "placement_graph.urls"
WSGI_APPLICATION = "placement_graph.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {"context_processors": []},
    },
]

# We deliberately do not use Django's relational ORM/database for domain
# data -- CognoDB (graph) is the only data store for students, alumni,
# companies, roles, skills and relationships. This dummy sqlite entry only
# exists because Django's contenttypes/staticfiles apps expect a DATABASES
# setting to be present; no domain tables are ever created here.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

CORS_ALLOWED_ORIGINS = [
    o.strip()
    for o in os.environ.get("CORS_ALLOWED_ORIGINS", "http://localhost:5173").split(",")
    if o.strip()
]

STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    # This API has no user accounts (django.contrib.auth is intentionally not
    # in INSTALLED_APPS -- CognoDB is the only data store). Without this,
    # DRF's default `request.user` tries to import AnonymousUser from
    # django.contrib.auth.models and blows up with an app_label error on
    # every request.
    "UNAUTHENTICATED_USER": None,
}

# --- CognoDB (graph database) connection settings ---
NEO4J_URI = os.environ.get("NEO4J_URI", "")
NEO4J_USER = os.environ.get("NEO4J_USER", "cognodb")
NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD", "")