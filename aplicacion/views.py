from django.shortcuts import render, get_object_or_404, redirect
from .models import *
from django.db.models import Prefetch, Q, Count, Avg
from aplicacion.models import Restaurant, Photo, Dish, Tag, Cuisine
from .forms import RestaurantReviewForm
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.contrib import messages


# ============================
#   HOME: Lista de restaurantes
# ============================
def home(request):
    """
    Muestra todos los restaurantes disponibles en la página principal.
    Cada restaurante incluye prefetch de fotos de categoría 'other'
    ordenadas por ID, para usar la primera como portada.
    """
    restaurantes = (
        Restaurant.objects.prefetch_related(
            Prefetch(
                'photos',
                queryset=Photo.objects.filter(category='other').order_by('id'),
                to_attr='cover_photos'
            )
        )
    )
    return render(request, 'home.html', {'restaurantes': restaurantes})


# =====================================================
#   DETALLE DE UN RESTAURANTE (vista al hacer clic)
# =====================================================
def detalle_restaurante(request, restaurante_id):
    """
    Muestra la página individual de un restaurante.
    Incluye un formulario vacío de reseña (para el modal).
    """
    restaurante = get_object_or_404(Restaurant, pk=restaurante_id)
    form = RestaurantReviewForm()

    return render(request, "detalle_restaurante.html", {
        "restaurante": restaurante,
        "form": form
    })


# ============================================
#   BUSCADOR – Filtrado avanzado y agrupación
# ============================================
def buscar(request):
    """
    Procesa filtros de búsqueda para restaurantes y platos.
    Admite:
        - Texto libre (nombre, dirección, tags, cocina)
        - Rating mínimo
        - Precio máximo
        - Múltiples tags seleccionados
        - Múltiples tipos de cocina
    Retorna restaurantes agrupados junto con los platos que calzan.
    """

    # ===== Captura de parámetros =====
    q = (request.GET.get("q") or "").strip()
    rating_min_raw = (request.GET.get("rating_min") or "").strip()
    price_max_raw = (request.GET.get("price_max") or "").strip()
    tag_raw = (request.GET.get("tag") or "").strip()

    tags_list = [t for t in request.GET.getlist('tag') if t.strip()]
    cuisines_list = [c for c in request.GET.getlist('cuisine') if c.strip()]

    # Helper para convertir a int
    def to_int(value):
        try:
            return int(value)
        except ValueError:
            return None

    rating_min = to_int(rating_min_raw) if rating_min_raw else None
    price_max = to_int(price_max_raw) if price_max_raw else None

    # Si no hay filtros, se muestra sólo el formulario
    has_filters = any([
        q, rating_min is not None, price_max is not None,
        tag_raw, tags_list, cuisines_list
    ])

    if not has_filters:
        return render(request, "buscar.html", {
            "q": "",
            "rating_min": "",
            "price_max": "",
            "tag": "",
            "tags": [],
            "cuisines": [],
            "restaurant_groups": [],
            "counts": {"restaurants": 0, "dishes": 0},
        })


    # ===== Bases de consulta =====
    restaurants_qs = Restaurant.objects.all()
    dishes_qs = Dish.objects.all()

    # ------- Texto libre -------
    if q:
        restaurants_qs = restaurants_qs.filter(
            Q(name__icontains=q) |
            Q(address__icontains=q) |
            Q(cuisines__name__icontains=q) |
            Q(tags__name__icontains=q) |
            Q(tags__code__icontains=q)
        )

        dishes_qs = dishes_qs.filter(
            Q(name__icontains=q) |
            Q(dish_type__name__icontains=q) |
            Q(dish_type__code__icontains=q) |
            Q(tags__name__icontains=q) |
            Q(tags__code__icontains=q) |
            Q(restaurant__name__icontains=q)
        )

    # ------- Rating mínimo -------
    if rating_min is not None:
        restaurants_qs = restaurants_qs.filter(avg_rating__gte=rating_min)
        dishes_qs = dishes_qs.filter(restaurant__avg_rating__gte=rating_min)

    # ------- Precio máximo -------
    if price_max is not None:
        restaurants_qs = restaurants_qs.filter(price__lte=price_max)
        dishes_qs = dishes_qs.filter(restaurant__price__lte=price_max)

    # ------- Tags múltiples -------
    if tags_list:
        restaurants_qs = restaurants_qs.filter(tags__code__in=tags_list)
        dishes_qs = dishes_qs.filter(
            Q(tags__code__in=tags_list) |
            Q(restaurant__tags__code__in=tags_list)
        )
    elif tag_raw:
        restaurants_qs = restaurants_qs.filter(
            Q(tags__code__icontains=tag_raw) |
            Q(tags__name__icontains=tag_raw)
        )
        dishes_qs = dishes_qs.filter(
            Q(tags__code__icontains=tag_raw) |
            Q(tags__name__icontains=tag_raw) |
            Q(restaurant__tags__code__icontains=tag_raw) |
            Q(restaurant__tags__name__icontains=tag_raw)
        )

    # ------- Cuisines múltiples -------
    if cuisines_list:
        restaurants_qs = restaurants_qs.filter(cuisines__name__in=cuisines_list)
        dishes_qs = dishes_qs.filter(restaurant__cuisines__name__in=cuisines_list)


    # ===== Prefetch + anotaciones =====
    restaurants_qs = (
        restaurants_qs
        .prefetch_related(
            Prefetch(
                "photos",
                queryset=Photo.objects.filter(category="other").order_by("id"),
                to_attr="cover_photos"
            ),
            "tags"
        )
        .annotate(n_dishes=Count("dishes", distinct=True))
        .distinct()
        .order_by("name")
    )

    dishes_qs = (
        dishes_qs
        .select_related("restaurant", "dish_type")
        .prefetch_related("tags")
        .distinct()
        .order_by("restaurant__name", "name")
    )

    restaurants = list(restaurants_qs)
    dishes = list(dishes_qs)

    # ===== Agrupación por restaurante =====
    restaurant_map = {}

    # Restaurantes que calzan directamente
    for r in restaurants:
        restaurant_map[r.id] = {"restaurant": r, "dishes": []}

    # Restaurantes que aparecen por un plato relevante
    for d in dishes:
        rid = d.restaurant_id
        if rid not in restaurant_map:
            restaurant_map[rid] = {"restaurant": d.restaurant, "dishes": []}
        restaurant_map[rid]["dishes"].append(d)

    restaurant_groups = list(restaurant_map.values())


    # ===== Contexto final =====
    return render(request, "buscar.html", {
        "q": q,
        "rating_min": rating_min_raw,
        "price_max": price_max_raw,
        "tag": tag_raw,
        "tags": tags_list,
        "cuisines": cuisines_list,
        "restaurant_groups": restaurant_groups,
        "counts": {
            "restaurants": len(restaurant_groups),
            "dishes": len(dishes),
        },
    })


# ================================================
#   FAVORITOS: Añadir o quitar un restaurante
# ================================================
@login_required
def toggle_favorito(request, restaurante_id):
    """
    Marca o desmarca un restaurante como favorito del usuario logueado.
    """
    restaurante = get_object_or_404(Restaurant, id=restaurante_id)
    usuario = request.user

    if restaurante in usuario.favoritos.all():
        usuario.favoritos.remove(restaurante)
    else:
        usuario.favoritos.add(restaurante)

    return redirect('detalle_restaurante', restaurante_id=restaurante.id)


# ========================
#   Página de reseñas
# ========================
def resenas(request):
    """Página estática para ver reseñas generales."""
    return render(request, 'resenas.html')


# ======================================================
#   Crear reseña (solo usuarios autenticados)
# ======================================================
@login_required
def crear_resena(request, restaurante_id):
    """
    Permite crear una reseña:
        - Guarda la reseña
        - Guarda tags seleccionados
        - Agrega foto al carrusel
        - Actualiza rating promedio del restaurante
    Usamos transaction.atomic() para evitar reseñas incompletas.
    """
    restaurante = get_object_or_404(Restaurant, pk=restaurante_id)

    if request.method == 'POST':
        form = RestaurantReviewForm(request.POST, request.FILES)

        if form.is_valid():
            try:
                with transaction.atomic():
                    # Guardar reseña
                    review = form.save(commit=False)
                    review.restaurant = restaurante
                    review.user = request.user
                    review.save()

                    # Guardar tags
                    selected_tags = form.cleaned_data.get('tags')
                    review.tags.set(selected_tags)

                    # Añadir tags al restaurante
                    if selected_tags:
                        restaurante.tags.add(*selected_tags)

                    # Guardar foto asociada
                    if review.photo:
                        Photo.objects.create(
                            uploaded_by=request.user,
                            restaurant=restaurante,
                            category=Photo.Category.OTHER,
                            category_label="Review de Usuario",
                            image=review.photo
                        )

                    # Recalcular promedio de rating
                    nuevo_promedio = restaurante.reviews.aggregate(Avg('rating'))['rating__avg']
                    cantidad_resenas = restaurante.reviews.count()

                    restaurante.avg_rating = round(nuevo_promedio, 1) if nuevo_promedio else 0
                    restaurante.review_count = cantidad_resenas
                    restaurante.save()

                    messages.success(request, "¡Gracias! Tu reseña ha sido publicada.")
                    return redirect('detalle_restaurante', restaurante_id=restaurante_id)

            except Exception as e:
                messages.error(request, f"Hubo un error al guardar tu reseña: {e}")
                return redirect('detalle_restaurante', restaurante_id=restaurante_id)

        else:
            messages.error(request, "Error en el formulario. Verifica los datos.")
            return redirect('detalle_restaurante', restaurante_id=restaurante_id)
