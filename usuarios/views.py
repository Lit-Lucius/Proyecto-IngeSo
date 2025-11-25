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
    user = request.user
    # Reseñas del usuario
    reseñas = RestaurantReview.objects.filter(user=user)
    favoritos = user.favoritos.all() 
    return render(request, 'usuarios/perfil.html', {
        'usuario': user,
        'reseñas': reseñas,
        'favoritos': favoritos
    })

def registro(request):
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
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')  # <--- aquí
        else:
            # mostrar mensaje de error
            return render(request, 'usuarios/login.html', {'error': 'Usuario o contraseña incorrectos'})
    return render(request, 'usuarios/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def favoritos(request):
    usuario = request.user
    return render(request, 'usuarios/favoritos.html', {
        "favoritos": getattr(usuario, "favoritos", None)
    })

@login_required
def resenas(request):
    usuario = request.user
    resenas_usuario = RestaurantReview.objects.filter(user=usuario)

    return render(request, 'usuarios/resenas.html', {
        "resenas": resenas_usuario
    })

@login_required
@login_required
def editar_resena(request, review_id):
    # 1. Obtener la reseña (asegurando que exista)
    review = get_object_or_404(RestaurantReview, pk=review_id)

    # 2. Seguridad: Solo el dueño puede editarla
    if request.user != review.user:
        return redirect('home') # O mandar un error 403

    if request.method == 'POST':
        # 3. Cargamos el formulario con los datos nuevos (POST) Y la instancia vieja
        form = RestaurantReviewForm(request.POST, request.FILES, instance=review)
        
        if form.is_valid():
            form.save()
            
            # Opcional: Recalcular promedio del restaurante por si cambió el rating
            # (Puedes copiar la lógica de promedio de crear_resena aquí si quieres ser exacto)
            
            messages.success(request, "Reseña actualizada correctamente.")
            return redirect('resenas') # O a donde quieras redirigir
    else:
        # 4. GET: Cargamos el formulario "lleno" con los datos de la reseña (instance=review)
        form = RestaurantReviewForm(instance=review)

    return render(request, 'usuarios/editar_resena.html', {'form': form, 'resena': review})


@login_required
def eliminar_resena(request, review_id):
    review = get_object_or_404(RestaurantReview, pk=review_id)
    
    # Seguridad: Solo el dueño borra
    if request.user == review.user:
        # Si es POST (viene del modal) -> Borramos
        if request.method == 'POST':
            review.delete()
            messages.success(request, "Reseña eliminada correctamente.")
            return redirect('resenas') # Redirige a la misma lista
            
        # Si por alguna razón entran por GET (url directa),
        # podriamos redirigir o mostrar la página antigua. 
        # Como ahora usamos modal, lo mejor es redirigir a la lista si entran por GET.
        return redirect('resenas') 
        
    return redirect('home')


@login_required
def editar_perfil(request):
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
    usuario = request.user
    favoritos = usuario.favoritos.all()   # ← así se obtienen
    return render(request, 'usuarios/favoritos.html', {"favoritos": favoritos})
