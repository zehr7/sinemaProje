from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class CustomUserCreationForm(UserCreationForm):
    # E-mail alanını ekliyoruz ve zorunlu yapıyoruz
    email = forms.EmailField(required=True, label="E-Posta Adresi", help_text="Biletleriniz bu adrese gönderilecektir.")

    class Meta:
        model = User
        fields = ("username", "email") # Formda görünecek alanlar