import os
from dotenv import load_dotenv
load_dotenv()
from pathlib import Path
import certifi
import ssl
from django.core.mail.backends.smtp import EmailBackend as DefaultEmailBackend

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Quick-start development settings - unsuitable for production
DEMO = bool(os.getenv("VERCEL") and not os.getenv("DATABASE_URL"))
if DEMO:
    from django.core.management.utils import get_random_secret_key
    SECRET_KEY = os.getenv("MEMBER_SIGNING_KEY") or get_random_secret_key()
else:
    SECRET_KEY = os.environ["SECRET_KEY"]
DEBUG = os.getenv("DEBUG", "0") == "1"
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

# settings.py (add at the bottom)
# settings.py (replace the old TWILIO stuff at the bottom)
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_VERIFY_SERVICE_SID = os.getenv("TWILIO_VERIFY_SERVICE_SID", "")

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'accounts',
    'chat',
    'sim',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'case_companion.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'case_companion.wsgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / "static"]

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Define custom user model
AUTH_USER_MODEL = 'accounts.CustomUser'

# Redirects
LOGIN_REDIRECT_URL = 'profile'
LOGOUT_REDIRECT_URL = 'index'
login_url = 'login'
# Custom Email Backend with Proper SSL
class CustomEmailBackend(DefaultEmailBackend):
    def __init__(self, host=None, port=None, username=None, password=None, use_tls=None, fail_silently=False, timeout=None, **kwargs):
        super().__init__(
            host=host or 'smtp.gmail.com',
            port=port or 587,
            username=username,
            password=password,
            use_tls=use_tls if use_tls is not None else True,
            fail_silently=fail_silently,
            timeout=timeout or 10,
            **kwargs
        )
        # Use certifi’s CA bundle
        self.ssl_context = ssl.create_default_context(cafile=certifi.where())

    def open(self):
        if self.connection:
            return False
        try:
            self.connection = self.connection_class(self.host, self.port, timeout=self.timeout)
            if self.use_tls:
                self.connection.starttls(context=self.ssl_context)
            if self.username and self.password:
                self.connection.login(self.username, self.password)
            return True
        except Exception as e:
            if not self.fail_silently:
                raise
            return False

# Email settings
EMAIL_BACKEND = 'case_companion.settings.CustomEmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_TIMEOUT = 10  # Add timeout for stability

# Google Sign-In settings
GOOGLE_OAUTH_CLIENT_ID = os.getenv("GOOGLE_OAUTH_CLIENT_ID", "")
if not GOOGLE_OAUTH_CLIENT_ID and not os.getenv("VERCEL"):
    raise ValueError("GOOGLE_OAUTH_CLIENT_ID missing in .env")

SECURE_REFERRER_POLICY = 'no-referrer-when-downgrade'
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin-allow-popups"


# curo_health/settings.py
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / "case_companion/static"]

if os.getenv("VERCEL") and not GOOGLE_OAUTH_CLIENT_ID:
    GOOGLE_OAUTH_CLIENT_ID = "unconfigured.invalid"

STATIC_ROOT = BASE_DIR / "staticfiles"
if os.getenv("VERCEL"):
    import dj_database_url
    DEBUG = False
    ALLOWED_HOSTS = [os.getenv(k) for k in ("VERCEL_URL", "VERCEL_PROJECT_PRODUCTION_URL", "VERCEL_BRANCH_URL", "PUBLIC_HOST") if os.getenv(k)]
    CSRF_TRUSTED_ORIGINS = ["https://" + host for host in ALLOWED_HOSTS]
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    CSRF_COOKIE_SECURE = SESSION_COOKIE_SECURE = True
    if DEMO:
        ROOT_URLCONF = "portfolio"
        if os.getenv("PORTFOLIO_DATABASE_URL"):
            DATABASES["default"] = dj_database_url.parse(
                os.environ["PORTFOLIO_DATABASE_URL"], ssl_require=True, conn_max_age=0
            )
            DATABASES["default"]["OPTIONS"].update(connect_timeout=8, prepare_threshold=None)
        else:
            DATABASES["default"]["NAME"] = ":memory:"
    else:
        DATABASES["default"] = dj_database_url.parse(os.environ["DATABASE_URL"], ssl_require=True)
