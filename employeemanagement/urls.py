from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from ninja import NinjaAPI
from users.api import router as users_router
from app.api import router as app_router
from projects.api import router as projects_router

api = NinjaAPI(
    title='Employee Management API',
    version='1.0.0',
    urls_namespace='api',
)

api.add_router('/users', users_router, tags=['Users'])
api.add_router('/app', app_router, tags=['App'])
api.add_router('/projects', projects_router, tags=['Projects'])

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', api.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)