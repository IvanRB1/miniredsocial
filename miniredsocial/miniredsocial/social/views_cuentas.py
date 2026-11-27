# social/views_cuentas.py  ->  PERSONA 1
# Responsabilidad: registro, login, logout, perfil publico,
# editar perfil (foto y biografia), seguir y dejar de seguir.
#
# Nota: en la plantilla del equipo NO hay forms.py, por eso los
# formularios viven aqui. Si despues crean forms.py, muevan las
# 3 clases de abajo a ese archivo y cambien el import.

from django import forms
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Perfil, Seguimiento


# ------------------------------------------------------------------
# Formularios de la Persona 1
# ------------------------------------------------------------------
class RegistroForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]


class PerfilForm(forms.ModelForm):
    class Meta:
        model = Perfil
        fields = ["biografia", "foto"]


class DatosUsuarioForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]


def _destino_seguro(request):
    """Evita redirecciones a sitios externos (open redirect)."""
    destino = request.POST.get("next") or request.GET.get("next") or ""
    if destino.startswith("/") and not destino.startswith("//"):
        return destino
    return "feed"


# ------------------------------------------------------------------
# 1. Registro  (entregar este y el login PRIMERO)
# ------------------------------------------------------------------
def registro(request):
    if request.user.is_authenticated:
        return redirect("feed")

    if request.method == "POST":
        form = RegistroForm(request.POST)
        if form.is_valid():
            form.save()
            usuario = authenticate(
                request,
                username=form.cleaned_data["username"],
                password=form.cleaned_data["password1"],
            )
            if usuario is not None:
                Perfil.objects.get_or_create(usuario=usuario)
                login(request, usuario)
                messages.success(request, "¡Bienvenido a MiniRedSocial!")
                return redirect("feed")
        messages.error(request, "Revisa los errores del formulario.")
    else:
        form = RegistroForm()

    return render(request, "cuentas/registro.html", {"form": form})


# ------------------------------------------------------------------
# 2. Login / logout
# ------------------------------------------------------------------
def login_view(request):
    if request.user.is_authenticated:
        return redirect(_destino_seguro(request))

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, f"Hola, {request.user.username}!")
            return redirect(_destino_seguro(request))
        messages.error(request, "Usuario o contraseña incorrectos.")
    else:
        form = AuthenticationForm(request)

    return render(
        request,
        "cuentas/login.html",
        {
            "form": form,
            "next": request.POST.get("next") or request.GET.get("next") or "",
        },
    )


def logout_view(request):
    logout(request)
    messages.info(request, "Cerraste sesión.")
    return redirect("login")


# ------------------------------------------------------------------
# 3. Perfil público
# ------------------------------------------------------------------
def perfil(request, username):
    usuario = get_object_or_404(User, username=username)
    perfil_usuario, _ = Perfil.objects.get_or_create(usuario=usuario)
    seguidores = Seguimiento.objects.filter(seguido=usuario).select_related("seguidor")
    siguiendo = Seguimiento.objects.filter(seguidor=usuario).select_related("seguido")
    ya_sigue = (
        request.user.is_authenticated
        and Seguimiento.objects.filter(seguidor=request.user, seguido=usuario).exists()
    )

    return render(
        request,
        "cuentas/perfil.html",
        {
            "usuario": usuario,
            "perfil_usuario": perfil_usuario,
            "seguidores": seguidores,
            "siguiendo": siguiendo,
            "ya_sigue": ya_sigue,
            "es_mi_perfil": request.user == usuario,
        },
    )


# ------------------------------------------------------------------
# 4. Editar perfil (foto + biografía + datos basicos)
# ------------------------------------------------------------------
@login_required
def editar_perfil(request):
    perfil_usuario, _ = Perfil.objects.get_or_create(usuario=request.user)

    if request.method == "POST":
        perfil_form = PerfilForm(request.POST, request.FILES, instance=perfil_usuario)
        usuario_form = DatosUsuarioForm(request.POST, instance=request.user)
        if perfil_form.is_valid() and usuario_form.is_valid():
            perfil_form.save()
            usuario_form.save()
            messages.success(request, "Perfil actualizado.")
            return redirect("perfil", username=request.user.username)
    else:
        perfil_form = PerfilForm(instance=perfil_usuario)
        usuario_form = DatosUsuarioForm(instance=request.user)

    return render(
        request,
        "cuentas/editar_perfil.html",
        {"perfil_form": perfil_form, "usuario_form": usuario_form},
    )


# ------------------------------------------------------------------
# 5. Seguir / dejar de seguir
# ------------------------------------------------------------------
@login_required
@require_POST
def seguir(request, user_id):
    usuario = get_object_or_404(User, pk=user_id)
    if usuario == request.user:
        messages.error(request, "No puedes seguirte a ti mismo.")
    else:
        Seguimiento.objects.get_or_create(seguidor=request.user, seguido=usuario)
        messages.success(request, f"Ahora sigues a {usuario.username}.")
    return redirect("perfil", username=usuario.username)


@login_required
@require_POST
def dejar_de_seguir(request, user_id):
    usuario = get_object_or_404(User, pk=user_id)
    Seguimiento.objects.filter(seguidor=request.user, seguido=usuario).delete()
    messages.info(request, f"Ya no sigues a {usuario.username}.")
    return redirect("perfil", username=usuario.username)


# ------------------------------------------------------------------
# 6. Lista de seguidores / siguiendo
# ------------------------------------------------------------------
def lista_seguidores(request, username):
    usuario = get_object_or_404(User, username=username)
    seguidores = Seguimiento.objects.filter(seguido=usuario).select_related("seguidor")
    siguiendo = Seguimiento.objects.filter(seguidor=usuario).select_related("seguido")
    return render(
        request,
        "cuentas/lista_seguidores.html",
        {
            "usuario": usuario,
            "seguidores": seguidores,
            "siguiendo": siguiendo,
        },
    )
