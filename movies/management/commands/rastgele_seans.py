from django.core.management.base import BaseCommand
from django.utils import timezone
from movies.models import Movie, Hall, Showtime, Cinema
import random
from datetime import timedelta

class Command(BaseCommand):
    help = 'Her film için her sinemada garanti seans oluşturur'

    def handle(self, *args, **kwargs):
        self.stdout.write("Garantili seanslar oluşturuluyor... 🎬")

        # 1. Tüm verileri çek
        movies = list(Movie.objects.all())
        cinemas = list(Cinema.objects.all())
        
        if not movies:
            self.stdout.write(self.style.ERROR("HATA: Hiç film eklememişsin! Önce admin panelinden film ekle."))
            return

        # 2. Önümüzdeki 7 gün için döngü
        today = timezone.now().date()
        count = 0
        
        # Algoritma: HER FİLMİ -> HER SİNEMAYA koy
        for movie in movies:
            for cinema in cinemas:
                # Bu sinemanın salonlarını bul
                halls = Hall.objects.filter(cinema=cinema)
                
                # Eğer sinemanın salonu yoksa seans ekleyemeyiz
                if not halls.exists():
                    self.stdout.write(self.style.WARNING(f"UYARI: {cinema.name} sinemasının hiç salonu yok! Seans eklenemedi."))
                    continue
                
                # Şimdilik ilk salonu alalım (Demo proje olduğu için yeterli)
                target_hall = halls.first() 
                
                for i in range(7): # 7 Gün boyunca
                    target_date = today + timedelta(days=i)
                    
                    # Her filme günde 3 seans verelim
                    # Çakışmayı önlemek için saati film ID'sine göre kaydıralım
                    base_hour = 10 + (movie.id % 3) # 10:00, 11:00, 12:00 gibi başlar
                    seans_hours = [base_hour, base_hour + 4, base_hour + 8] # 4'er saat arayla
                    
                    for hour in seans_hours:
                        # Saati ayarla
                        if hour >= 24: hour -= 24 # Gece yarısını geçerse başa dön
                        
                        start_time = timezone.now().replace(
                            year=target_date.year,
                            month=target_date.month,
                            day=target_date.day,
                            hour=hour,
                            minute=0,
                            second=0,
                            microsecond=0
                        )
                        
                        # Çakışma var mı diye bak, yoksa ekle
                        if not Showtime.objects.filter(hall=target_hall, start_time=start_time).exists():
                            Showtime.objects.create(
                                movie=movie,
                                hall=target_hall,
                                start_time=start_time,
                                price=250.00
                            )
                            count += 1
                            
        self.stdout.write(self.style.SUCCESS(f"✅ İŞLEM TAMAM! Toplam {count} adet garanti seans eklendi."))