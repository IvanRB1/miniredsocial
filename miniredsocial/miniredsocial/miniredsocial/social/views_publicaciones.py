# social/views_publicaciones.py -> PERSONA 2
# Responsabilidad: feed, crear, editar, eliminar y detalle de publicaciones.
# En la plantilla del equipo no hay forms.py, por eso el formulario vive aquí.

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from .models import MeGusta, Publicacion, Seguimiento


def marcar_likes(publicaciones, usuario):
    """Agrega `ya_le_gusta` a cada publicación para la plantilla."""
    me_gusta = set()
    if usuario.is_authenticated:
        me_gusta = set(
            MeGusta.objects.filter(usuario=usuario).values_list("publicacion_id", flat=True)
        )
    for publicacion in publicaciones:
        publicacion.ya_le_gusta = publicacion.pk in me_gusta
    return publicaciones


class PublicacionForm(forms.ModelForm):
    class Meta:
        model = Publicacion
        fields = ["contenido", "imagen"]


def _usuarios_que_sigue(usuario):
    """IDs de los usuarios a los que sigue `usuario` (para el feed)."""
    return list(Seguimiento.objects.filter(seguidor=usuario).values_list("seguido_id", flat=True))


def feed(request):
    """Muestra las publicaciones propias y de los usuarios seguidos."""
    publicaciones = Publicacion.objects.select_related("usuario")

    if request.user.is_authenticated:
        seguidos = _usuarios_que_sigue(request.user)
        publicaciones = publicaciones.filter(usuario_id__in=[request.user.id] + seguidos)

    paginador = Paginator(publicaciones, 10)
    pagina = marcar_likes(paginador.get_page(request.GET.get("page")), request.user)

    form = PublicacionForm() if request.user.is_authenticated else None
    return render(
        request,
        "publicaciones/feed.html",
        {
            "publicaciones": pagina,
            "form": form,
            "page_obj": pagina,
        },
    )


@login_required
def crear_publicacion(request):
    if request.method == "POST":
        form = PublicacionForm(request.POST, request.FILES)
        if form.is_valid():
            publicacion = form.save(commit=False)
            publicacion.usuario = request.user
            publicacion.save()
            messages.success(request, "Publicación creada.")
            return redirect("detalle_publicacion", pk=publicacion.pk)
    else:
        form = PublicacionForm()

    return render(request, "publicaciones/crear.html", {"form": form})


@login_required
def editar_publicacion(request, pk):
    publicacion = get_object_or_404(Publicacion, pk=pk, usuario=request.user)

    if request.method == "POST":
        form = PublicacionForm(request.POST, request.FILES, instance=publicacion)
        if form.is_valid():
            form.save()
            messages.success(request, "Publicación actualizada.")
            return redirect("detalle_publicacion", pk=publicacion.pk)
    else:
        form = PublicacionForm(instance=publicacion)

    return render(
        request,
        "publicaciones/editar.html",
        {"form": form, "publicacion": publicacion},
    )


@login_required
def eliminar_publicacion(request, pk):
    publicacion = get_object_or_404(Publicacion, pk=pk, usuario=request.user)
    if request.method == "POST":
        publicacion.delete()
        messages.success(request, "Publicación eliminada.")
        return redirect("feed")
    return render(
        request,
        "publicaciones/eliminar.html",
        {"publicacion": publicacion},
    )


def detalle_publicacion(request, pk):
    publicacion = get_object_or_404(
        Publicacion.objects.select_related("usuario"), pk=pk
    )
    marcar_likes([publicacion], request.user)
    return render(
        request,
        "publicaciones/detalle.html",
        {"publicacion": publicacion},
    )


@login_required
def publicaciones_de_usuario(request, username):
    """Publicaciones de un perfil concreto (enlace desde la Persona 1)."""
    from django.contrib.auth.models import User

    usuario = get_object_or_404(User, username=username)
    publicaciones = Publicacion.objects.filter(usuario=usuario).select_related("usuario")
    paginador = Paginator(publicaciones, 10)
    pagina = marcar_likes(paginador.get_page(request.GET.get("page")), request.user)
    return render(
        request,
        "publicaciones/feed.html",
        {
            "publicaciones": pagina,
            "form": None,
            "page_obj": pagina,
            "perfil_usuario": usuario,
        },
    )
