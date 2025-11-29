from django.contrib import admin
from django.urls import path, include
from django.shortcuts import render
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # Página principal
    path('', lambda request: render(request, 'home.html'), name='home'),

    # Rutas de la app login
    path('', include('login.urls')),
]

# 👇 ESTO ES LO QUE TE FALTABA PARA MOSTRAR ARCHIVOS MEDIA (incluye imágenes de perfil)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
