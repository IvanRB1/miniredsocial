# config/urls.py -> archivo COMPARTIDO por los 3 integrantes.
# OJO: en este proyecto NO existe social/urls.py. Las vistas se importan
# directamente desde el paquete social.

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from social import views_cuentas, views_interacciones, views_publicaciones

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
    path(
        "dejar-seguir/<int:user_id>/",
        views_cuentas.dejar_de_seguir,
        name="dejar_seguir",
    ),
    path(
        "seguidores/<str:username>/",
        views_cuentas.lista_seguidores,
        name="lista_seguidores",
    ),

    # ===== PERSONA 2: publicaciones =====
    path("", views_publicaciones.feed, name="feed"),
    path("publicar/", views_publicaciones.crear_publicacion, name="crear_publicacion"),
    path(
        "publicacion/<int:pk>/",
        views_publicaciones.detalle_publicacion,
        name="detalle_publicacion",
    ),
    path(
        "publicacion/<int:pk>/editar/",
        views_publicaciones.editar_publicacion,
        name="editar_publicacion",
    ),
    path(
        "publicacion/<int:pk>/eliminar/",
        views_publicaciones.eliminar_publicacion,
        name="eliminar_publicacion",
    ),
    path(
        "publicaciones/<str:username>/",
        views_publicaciones.publicaciones_de_usuario,
        name="publicaciones_usuario",
    ),

    # ===== PERSONA 3: interacciones =====
    path("buscar/", views_interacciones.buscar, name="buscar"),
    path("notificaciones/", views_interacciones.notificaciones, name="notificaciones"),
    path(
        "comentario/<int:pk>/crear/",
        views_interacciones.crear_comentario,
        name="crear_comentario",
    ),
    path(
        "comentario/<int:pk>/eliminar/",
        views_interacciones.eliminar_comentario,
        name="eliminar_comentario",
    ),
    path("like/<int:pk>/", views_interacciones.dar_like, name="dar_like"),
    path("unlike/<int:pk>/", views_interacciones.quitar_like, name="quitar_like"),
    path(
        "notificacion/<int:pk>/leida/",
        views_interacciones.marcar_notificacion_leida,
        name="marcar_notificacion_leida",
    ),
    path(
        "notificaciones/leidas/",
        views_interacciones.marcar_todas_leidas,
        name="marcar_todas_leidas",
    ),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
