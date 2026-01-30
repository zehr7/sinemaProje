from django.db import models
from django.contrib.auth.models import User

# 1. YENİ: Şehir Modeli
class City(models.Model):
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.name

# 2. YENİ: Sinema/AVM Modeli
class Cinema(models.Model):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='cinemas')
    name = models.CharField(max_length=200) # Örn: Kanyon AVM, Optimum
    address = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name} ({self.city.name})"

# 3. GÜNCELLEME: Salon artık bir Sinemaya ait olmalı
class Hall(models.Model):
    cinema = models.ForeignKey(Cinema, on_delete=models.CASCADE, related_name='halls', null=True) # null=True geçici hata almamak için
    name = models.CharField(max_length=100)
    capacity = models.IntegerField()

    def __str__(self):
        return f"{self.name} - {self.cinema.name}"

class Movie(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    poster = models.ImageField(upload_to='posters/')
    release_date = models.DateField(auto_now_add=True) # Buradaki hata için default atamıştık, aynen kalsın
    duration = models.IntegerField(default=120)
    rating = models.FloatField(default=0.0)
    genre = models.CharField(max_length=100, default="Genel")

    def __str__(self):
        return self.title

class Showtime(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    hall = models.ForeignKey(Hall, on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    price = models.DecimalField(max_digits=6, decimal_places=2)

    def __str__(self):
        return f"{self.movie.title} - {self.start_time}"

class Seat(models.Model):
    hall = models.ForeignKey(Hall, on_delete=models.CASCADE)
    row = models.CharField(max_length=1)
    number = models.IntegerField()

    def __str__(self):
        return f"{self.hall.name} {self.row}{self.number}"

class Ticket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    showtime = models.ForeignKey(Showtime, on_delete=models.CASCADE)
    seat = models.ForeignKey(Seat, on_delete=models.CASCADE)
    
    # Adres bilgileri
    address = models.TextField(default="", blank=True)
    city = models.CharField(max_length=100, default="", blank=True)
    card_number = models.CharField(max_length=20, default="", blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

class Review(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    rating = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

