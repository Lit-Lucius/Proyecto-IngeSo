from django.urls import path, include
from . import views


urlpatterns = [
    path('', views.index, name='index'),
    path('reseñas/', views.reseñas_view, name='reseñas'),
    path('usuarios/', include('usuarios.urls')),

]
