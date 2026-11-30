from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Comentario, MeGusta, Notificacion, Publicacion
from .views_publicaciones import marcar_likes


@login_required
@require_POST
def crear_comentario(request, pk):
    publicacion = get_object_or_404(Publicacion, pk=pk)
    texto = request.POST.get("texto", "").strip()
    if texto:
        Comentario.objects.create(
            publicacion=publicacion, usuario=request.user, texto=texto
        )
        if publicacion.usuario != request.user:
            Notificacion.objects.create(
                usuario=publicacion.usuario,
                actor=request.user,
                publicacion=publicacion,
                mensaje=f"{request.user.username} comentó tu publicación.",
            )
    return redirect("detalle_publicacion", pk=pk)


@login_required
@require_POST
def eliminar_comentario(request, pk):
    comentario = get_object_or_404(Comentario, pk=pk, usuario=request.user)
    publicacion_id = comentario.publicacion_id
    comentario.delete()
    return redirect("detalle_publicacion", pk=publicacion_id)


@login_required
@require_POST
def dar_like(request, pk):
    publicacion = get_object_or_404(Publicacion, pk=pk)
    like, creado = MeGusta.objects.get_or_create(
        publicacion=publicacion, usuario=request.user
    )
    if creado and publicacion.usuario != request.user:
        Notificacion.objects.create(
            usuario=publicacion.usuario,
            actor=request.user,
            publicacion=publicacion,
            mensaje=f"A {request.user.username} le gustó tu publicación.",
        )

    return JsonResponse(
        {
            "ok": True,
            "like": True,
            "total": publicacion.me_gusta.count(),
        }
    )


@login_required
@require_POST
def quitar_like(request, pk):
    publicacion = get_object_or_404(Publicacion, pk=pk)
    MeGusta.objects.filter(publicacion=publicacion, usuario=request.user).delete()
    return JsonResponse(
        {
            "ok": True,
            "like": False,
            "total": publicacion.me_gusta.count(),
        }
    )


def buscar(request):
    query = request.GET.get("q", "").strip()
    usuarios = User.objects.none()
    publicaciones = Publicacion.objects.none()

    if query:
        usuarios = User.objects.filter(
            Q(username__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
        ).select_related("perfil")[:20]
        publicaciones = Publicacion.objects.filter(
            Q(contenido__icontains=query)
        ).select_related("usuario")[:20]

    publicaciones = marcar_likes(publicaciones, request.user)

    return render(
        request,
        "interacciones/buscar.html",
        {
            "query": query,
            "usuarios": usuarios,
            "publicaciones": publicaciones,
        },
    )


@login_required
def notificaciones(request):
    items = Notificacion.objects.filter(usuario=request.user).select_related("actor")
    return render(
        request,
        "interacciones/notificaciones.html",
        {
            "notificaciones": items,
            "sin_leer": items.filter(leida=False).count(),
        },
    )


@login_required
@require_POST
def marcar_notificacion_leida(request, pk):
    Notificacion.objects.filter(pk=pk, usuario=request.user).update(leida=True)
    return redirect("notificaciones")


@login_required
@require_POST
def marcar_todas_leidas(request):
    Notificacion.objects.filter(usuario=request.user, leida=False).update(leida=True)
    return redirect("notificaciones")
