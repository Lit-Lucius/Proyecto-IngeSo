from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator


# =====================================================
# Catálogos: valores reutilizables para clasificar datos
# =====================================================

class Cuisine(models.Model):
    """
    Tipo de cocina (p. ej. 'italiana', 'peruana', 'japonesa').
    Permite filtrar restaurantes en base a su estilo culinario.
    """
    name = models.CharField(max_length=100, unique=True)

    def __str__(self) -> str:
        return self.name


class Tag(models.Model):
    """
    Etiquetas unificadas para:
      - Requisitos dietarios (vegan, sin gluten, etc.)
      - Características del local (pet-friendly, accesible, etc.)
      - Cualquier otra clasificación útil.

    'scope' define a qué entidad aplica la etiqueta:
      - restaurant → sólo restaurantes
      - dish → sólo platos
      - both → cualquier entidad
    """
    SCOPE = [
        ("restaurant", "restaurant"),
        ("dish", "dish"),
        ("both", "both"),
    ]

    code = models.SlugField(max_length=100, unique=True)  # clave interna
    name = models.CharField(max_length=100, unique=True)  # nombre legible
    scope = models.CharField(max_length=20, choices=SCOPE, default="both")
    group = models.CharField(max_length=50, blank=True)   # agrupador opcional

    def __str__(self) -> str:
        return self.name


# =====================================================
# Platos genéricos (para búsquedas y normalización)
# =====================================================

class DishType(models.Model):
    """
    Plato canónico utilizado para unificar búsquedas.
    Ejemplos: 'papas-fritas', 'barros-luco', 'hamburguesa'.

    Permite:
      - Buscar restaurantes que ofrecen el mismo tipo de plato.
      - Manejar alias y sinónimos.
    """
    code = models.SlugField(max_length=100, unique=True)
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=50, blank=True)  # p. ej. 'entrada'

    class Meta:
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['code']),
        ]

    def __str__(self) -> str:
        return self.name


class DishTypeAlias(models.Model):
    """
    Alias o sinónimos que apuntan a un DishType canónico.
    Ejemplo: 'papitas' → 'papas-fritas'.
    Mejora la precisión y recall en búsquedas.
    """
    dish_type = models.ForeignKey(
        DishType, on_delete=models.CASCADE, related_name="aliases"
    )
    code = models.SlugField(max_length=100)
    name = models.CharField(max_length=100)

    class Meta:
        unique_together = ("dish_type", "code")

    def __str__(self) -> str:
        return f"{self.name} → {self.dish_type.name}"


# =====================================================
# Core del modelo: Restaurantes, platos, relaciones
# =====================================================

class Restaurant(models.Model):
    """
    Entidad principal del sistema. Representa un restaurante.

    - Guarda ubicación, precio, tipo de cocina, etiquetas (features).
    - Maneja rating promedio calculado desde las reseñas.
    """
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=100)
    lat = models.FloatField()
    lon = models.FloatField()

    # Rango de precios (1 a 5)
    price = models.IntegerField(choices=[(i, i) for i in range(1, 6)])

    # Sitio web opcional
    url = models.URLField(blank=True, null=True)

    # Clasificación del restaurante
    cuisines = models.ManyToManyField(Cuisine, blank=True)

    # Tags (con tabla intermedia para extender en el futuro)
    tags = models.ManyToManyField("Tag", through="RestaurantTag", blank=True)

    # Rating agregado
    avg_rating = models.FloatField(default=0)
    review_count = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["name"]),
            models.Index(fields=["address"]),
        ]

    def __str__(self) -> str:
        return self.name


class Dish(models.Model):
    """
    Plato ofrecido por un restaurante.

    Puede vincularse a un DishType para permitir búsquedas normalizadas.
    Ejemplo:
      Dish(name="Cheeseburger") → DishType("hamburguesa")
    """
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name="dishes"
    )
    dish_type = models.ForeignKey(
        DishType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="restaurant_dishes"
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price_ref = models.IntegerField(default=0)

    # Etiquetas propias (p. ej. vegano, picante, etc.)
    tags = models.ManyToManyField("Tag", through="DishTag", blank=True)

    class Meta:
        unique_together = ("restaurant", "name")

    def __str__(self) -> str:
        label = f"{self.name} @ {self.restaurant.name}"
        return f"{label} [{self.dish_type.name}]" if self.dish_type else label


# =====================================================
# Relaciones Many-to-Many explícitas
# =====================================================

class RestaurantTag(models.Model):
    """
    Relación entre restaurantes y tags.
    Se separa en tabla propia por posible metadata futura.
    """
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE)
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE)

    class Meta:
        unique_together = ("restaurant", "tag")

    def __str__(self) -> str:
        return f"{self.restaurant.name} ⟷ {self.tag.code}"


class DishTag(models.Model):
    """
    Relación entre Dish y Tag.
    Incluye flag 'cross_contamination' para avisar que puede existir
    contaminación cruzada en etiquetas dietarias.
    """
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE)
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE)
    cross_contamination = models.BooleanField(default=True)

    class Meta:
        unique_together = ("dish", "tag")

    def __str__(self) -> str:
        return (
            f"{self.dish.name} ⟷ {self.tag.code} "
            f"(cross_contamination={self.cross_contamination})"
        )


# =====================================================
# Fotos subidas por usuarios
# =====================================================

class Photo(models.Model):
    """
    Foto subida por usuarios, asociada a:
      - un restaurante (obligatorio),
      - opcionalmente a un plato.

    Tiene categorías predefinidas para análisis posterior y un campo
    libre 'category_label' cuando la categoría es 'other'.
    """
    class Category(models.TextChoices):
        KITCHEN = "kitchen", "kitchen"
        BATHROOM = "bathroom", "bathroom"
        TABLES = "tables", "tables"
        ENTRANCE = "entrance", "entrance"
        MENU = "menu", "menu"
        DISH = "dish", "dish"
        OTHER = "other", "other"

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True
    )
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name="photos"
    )
    dish = models.ForeignKey(
        Dish, on_delete=models.SET_NULL, null=True, blank=True, related_name="photos"
    )

    category = models.CharField(max_length=20, choices=Category.choices)
    category_label = models.CharField(
        max_length=50, blank=True,
        help_text='Requerido sólo cuando category="other".'
    )

    image = models.ImageField(upload_to="photos/", max_length=300)
    taken_at = models.DateField(null=True, blank=True)

    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        """
        Valida que 'category_label' sea obligatorio cuando la categoría es OTHER.
        """
        super().clean()
        if self.category == self.Category.OTHER and not self.category_label:
            raise ValidationError(
                {"category_label": 'Requerido cuando la categoría es "other".'}
            )

    def __str__(self):
        return f"Photo({self.restaurant.name}, cat={self.category})"


# =====================================================
# Reseñas de restaurantes
# =====================================================

class RestaurantReview(models.Model):
    """
    Reseña realizada por un usuario para un restaurante.

    Incluye:
      - rating (1.0 a 7.0)
      - comentario
      - foto opcional
      - tags adicionales (p. ej. buena atención, servicio lento)
      - timestamp automático
    """
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name="reviews"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )

    rating = models.FloatField(
        validators=[MinValueValidator(1.0), MaxValueValidator(7.0)]
    )
    comment = models.TextField(max_length=500)

    photo = models.ImageField(
        upload_to="review_photos/", blank=True, null=True
    )

    tags = models.ManyToManyField(Tag, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["restaurant", "created_at"]),
            models.Index(fields=["user", "created_at"]),
        ]

    def __str__(self):
        return (
            f"Review({self.user.username} → {self.restaurant.name}, "
            f"rating={self.rating})"
        )
