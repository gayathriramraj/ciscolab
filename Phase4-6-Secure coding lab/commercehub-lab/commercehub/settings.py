import os
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
# Local teaching environment only. Enable controls one at a time.
HARDEN = set(os.environ.get('LAB_CONTROLS','').split(','))
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY','local-only-demo-key-not-for-production')
DEBUG = True
ALLOWED_HOSTS = ['localhost','127.0.0.1','testserver']
ROOT_URLCONF = 'commercehub.urls'
INSTALLED_APPS = ['django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.staticfiles','shop']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','shop.middleware.LabHeaders']
TEMPLATES = [{'BACKEND':'django.template.backends.django.DjangoTemplates','APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth']}}]
DATABASES = {'default':{'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR/'db.sqlite3'}}
STATIC_URL = '/static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LOGIN_URL = '/login/'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/login/'
SECURE_CONTENT_TYPE_NOSNIFF = 'headers' in HARDEN
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin' if 'headers' in HARDEN else None
