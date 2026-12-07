import os
from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent.parent
SECRET_KEY=os.environ.get('DJANGO_SECRET_KEY','local-demo-only-not-for-production')
DEBUG=False
ALLOWED_HOSTS=['localhost','127.0.0.1']
ROOT_URLCONF='config.urls'
INSTALLED_APPS=['django.contrib.auth','django.contrib.contenttypes','rest_framework','training']
MIDDLEWARE=['django.middleware.security.SecurityMiddleware','django.middleware.common.CommonMiddleware']
DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':os.environ.get('SQLITE_PATH',str(BASE_DIR/'demo.sqlite3'))}}
if os.environ.get('POSTGRES_HOST'):
    DATABASES={'default':{'ENGINE':'django.db.backends.postgresql','HOST':os.environ['POSTGRES_HOST'],'PORT':os.environ.get('POSTGRES_PORT','5432'),'NAME':os.environ.get('POSTGRES_DB','training_demo'),'USER':os.environ.get('POSTGRES_USER','demo'),'PASSWORD':os.environ['POSTGRES_PASSWORD']}}
REST_FRAMEWORK={'DEFAULT_AUTHENTICATION_CLASSES':[],'DEFAULT_PERMISSION_CLASSES':['rest_framework.permissions.AllowAny'],'UNAUTHENTICATED_USER':None,'DEFAULT_RENDERER_CLASSES':['rest_framework.renderers.JSONRenderer']}
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
USE_TZ=True
TIME_ZONE='UTC'
DATA_UPLOAD_MAX_MEMORY_SIZE=2_500_000
