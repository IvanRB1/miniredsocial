# config/urls.py  ->  archivo COMPARTIDO por los 3 integrantes
# La Persona 1 solo agrega su bloque y su import. Las personas 2 y 3
# agregan los suyos debajo de sus comentarios.
#
# OJO: no existe social/urls.py en este proyecto. Las vistas se importan
# directamente desde el paquete social.

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from social import views_cuentas
# from social import views_publicaciones   # lo descomenta Persona 2
# from social import views_interacciones   # lo descomenta Persona 3

urlpatterns = [
    path("admin/", admin.site.urls),

    # ===== PERSONA 1: cuentas =====
    # 'perfil/editar/' va ANTES de 'perfil/<str:username>/':
    # si no, Django toma "editar" como si fuera un username.
    path("login/", views_cuentas.login_view, name="login"),
    path("registro/", views_cuentas.registro, name="registro"),
    path("logout/", views_cuentas.logout_view, name="logout"),
    path("perfil/editar/", views_cuentas.editar_perfil, name="editar_perfil"),
    path("perfil/<str:username>/", views_cuentas.perfil, name="perfil"),
    path("seguir/<int:user_id>/", views_cuentas.seguir, name="seguir"),
    path("dejar-seguir/<int:user_id>/", views_cuentas.dejar_de_seguir, name="dejar_seguir"),
    path("seguidores/<str:username>/", views_cuentas.lista_seguidores, name="lista_seguidores"),

    # ===== PERSONA 2: publicaciones (lo agrega Persona 2) =====
    # path("", views_publicaciones.feed, name="feed"),
    # path("publicar/", views_publicaciones.crear_publicacion, name="crear_publicacion"),

    # ===== PERSONA 3: interacciones (lo agrega Persona 3) =====
    # path("buscar/", views_interacciones.buscar, name="buscar"),
    # path("like/<int:pk>/", views_interacciones.dar_like, name="dar_like"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
