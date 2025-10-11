from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib import messages
from .forms import RegistroForm

def registro(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            usuario = User(
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                email=form.cleaned_data['email'],
                username=form.cleaned_data['email']  # el correo será el username
            )
            usuario.set_password(form.cleaned_data['password'])
            usuario.save()
            login(request, usuario)
            messages.success(request, "Registro exitoso. ¡Bienvenido!")
            return redirect('/')
    else:
        form = RegistroForm()
    return render(request, 'usuarios/registro.html', {'form': form})


def iniciar_sesion(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)
        if user:
            login(request, user)
            messages.success(request, "Sesión iniciada correctamente.")
            return redirect('/')
        else:
            messages.error(request, "Correo o contraseña incorrectos.")
    return render(request, 'usuarios/login.html')


def cerrar_sesion(request):
    logout(request)
    messages.info(request, "Has cerrado sesión correctamente.")
    return redirect('/')
