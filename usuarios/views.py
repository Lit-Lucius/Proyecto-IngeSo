from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

from aplicacion.forms import RestaurantReviewForm
from aplicacion.models import RestaurantReview
from .forms import RegistroUsuarioForm
from django.contrib.auth.decorators import login_required
from .forms import PerfilForm

@login_required
def perfil(request):
    """
    Vista del perfil del usuario.
    - Muestra la información del usuario autenticado.
    - Lista sus reseñas y restaurantes favoritos.
    """
    user = request.user
    reseñas = RestaurantReview.objects.filter(user=user)
    favoritos = user.favoritos.all()

    return render(request, 'usuarios/perfil.html', {
        'usuario': user,
        'reseñas': reseñas,
        'favoritos': favoritos
    })


def registro(request):
    """
    Registro de nuevos usuarios.
    - Si el método es POST, procesa el formulario.
    - Si es válido, crea el usuario y redirige al login.
    - Si es GET, simplemente muestra el formulario vacío.
    """
    if request.method == 'POST':
        form = RegistroUsuarioForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Usuario registrado correctamente.")
            return redirect('login')
    else:
        form = RegistroUsuarioForm()

    return render(request, 'usuarios/registro.html', {'form': form})


def login_view(request):
    """
    Vista de login.
    - Autentica al usuario usando username y password.
    - Si son correctos, redirige al home.
    - Si no, muestra un mensaje de error.
    """
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            return render(request, 'usuarios/login.html', {
                'error': 'Usuario o contraseña incorrectos'
            })

    return render(request, 'usuarios/login.html')


def logout_view(request):
    """
    Cierra la sesión del usuario actual y redirige al login.
    """
    logout(request)
    return redirect('login')


@login_required
def favoritos(request):
    """
    Muestra la lista de restaurantes marcados como favoritos por el usuario.
    """
    usuario = request.user
    favoritos = usuario.favoritos.all()

    return render(request, 'usuarios/favoritos.html', {"favoritos": favoritos})


@login_required
def resenas(request):
    """
    Lista todas las reseñas creadas por el usuario autenticado.
    """
    usuario = request.user
    resenas_usuario = RestaurantReview.objects.filter(user=usuario)

    return render(request, 'usuarios/resenas.html', {
        "resenas": resenas_usuario
    })


@login_required
def editar_resena(request, review_id):
    """
    Edita una reseña existente.
    - Solo el propietario puede editarla.
    - GET: muestra formulario con datos actuales.
    - POST: guarda cambios si el formulario es válido.
    """
    review = get_object_or_404(RestaurantReview, pk=review_id)

    # Seguridad: verificar que el usuario es dueño
    if request.user != review.user:
        return redirect('home')

    if request.method == 'POST':
        form = RestaurantReviewForm(request.POST, request.FILES, instance=review)

        if form.is_valid():
            form.save()
            messages.success(request, "Reseña actualizada correctamente.")
            return redirect('resenas')
    else:
        form = RestaurantReviewForm(instance=review)

    return render(request, 'usuarios/editar_resena.html', {
        'form': form,
        'resena': review
    })


@login_required
def eliminar_resena(request, review_id):
    """
    Elimina una reseña creada por el usuario.
    - Solo el propietario puede borrarla.
    - POST: acción definitiva (desde modal).
    - GET: redirige para evitar borrar por accidente.
    """
    review = get_object_or_404(RestaurantReview, pk=review_id)

    if request.user == review.user:
        if request.method == 'POST':
            review.delete()
            messages.success(request, "Reseña eliminada correctamente.")
            return redirect('resenas')

        # Si llegan por GET, simplemente redirigimos.
        return redirect('resenas')

    return redirect('home')


@login_required
def editar_perfil(request):
    """
    Permite editar los datos del perfil del usuario:
    - Foto de perfil
    - Nombre
    - Otros datos personalizados según PerfilForm.
    """
    usuario = request.user

    if request.method == 'POST':
        form = PerfilForm(request.POST, request.FILES, instance=usuario)
        if form.is_valid():
            form.save()
            return redirect('perfil')
    else:
        form = PerfilForm(instance=usuario)

    return render(request, 'usuarios/editar_perfil.html', {'form': form})


@login_required
def favoritos(request):
    """
    Vista final de favoritos:
    Renderiza la lista completa de restaurantes favoritos del usuario.
    """
    usuario = request.user
    favoritos = usuario.favoritos.all()
    return render(request, 'usuarios/favoritos.html', {"favoritos": favoritos})
