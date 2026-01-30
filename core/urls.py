from django.contrib import admin
from django.urls import path, include
# from movies.views import movie_list  <-- Bu satırı silebilirsin, gerek kalmadı.

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Buradaki boş tırnak (''), ana sayfaya girildiğinde direkt movies.urls'e yönlendirir.
    # Böylece localhost:8000/login/ veya localhost:8000/register/ şeklinde temiz linklerin olur.
    path('', include('movies.urls')), 
]