from django.shortcuts import render
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import ReseñaForm
from .models import Reseña

@login_required
def reseñas_view(request):
    if request.method == 'POST':
        form = ReseñaForm(request.POST, request.FILES)
        if form.is_valid():
            reseña = form.save(commit=False)
            reseña.usuario = request.user
            reseña.save()
            return redirect('reseñas')
    else:
        form = ReseñaForm()

    reseñas = Reseña.objects.all().order_by('-fecha')
    return render(request, 'aplicacion/reseñas.html', {'form': form, 'reseñas': reseñas})


# Create your views here.
def index(request):
    return render(request, "index.html")