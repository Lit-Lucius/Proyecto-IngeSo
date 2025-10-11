from django import forms
from .models import Reseña

class ReseñaForm(forms.ModelForm):
    class Meta:
        model = Reseña
        fields = ['comentario', 'estrellas', 'imagen']
        widgets = {
            'comentario': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Escribe tu reseña...'}),
            'estrellas': forms.NumberInput(attrs={'min': 1, 'max': 5}),
        }
