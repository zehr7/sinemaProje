from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.utils import timezone
from datetime import datetime
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.conf import settings # Mail ayarlarını çekmek için
import random # Kart numarası için

# Modeller ve Formlar
from .models import Movie, City, Cinema, Showtime, Seat, Ticket, Review
from .forms import CustomUserCreationForm

# --- YARDIMCI FONKSİYONLAR ---
def get_int_param(request, param_name):
    value = request.GET.get(param_name)
    if value and value.isdigit():
        return int(value)
    return None

def clean_date_param(request, param_name):
    value = request.GET.get(param_name)
    if value in [None, '', 'None', 'null']:
        return None
    return value

# --- 1. ANA SAYFA ---
# --- 1. ANA SAYFA VE FİLTRELEME ---
def movie_list(request):
    movies = Movie.objects.all()
    cities = City.objects.all()
    cinemas = []

    # Parametreleri al
    query = request.GET.get('q')  # <--- YENİ EKLENDİ: Arama Kelimesi
    selected_city = get_int_param(request, 'city')
    selected_cinema = get_int_param(request, 'cinema')
    selected_date = clean_date_param(request, 'date')
    selected_genre = request.GET.getlist('genres')
    sort_option = request.GET.get('sort')
    price_max = request.GET.get('price_max')

    # ARAMA FİLTRESİ (En başa koydum ki her şeyin içinde arasın)
    if query:
        movies = movies.filter(title__icontains=query)

    # Diğer Filtreler
    if selected_city:
        cinemas = Cinema.objects.filter(city_id=selected_city)
        if selected_cinema:
            if not cinemas.filter(id=selected_cinema).exists():
                selected_cinema = None

    if selected_genre:
        movies = movies.filter(genre__in=selected_genre)

    # Sıralama
    if sort_option == 'puan':
        movies = movies.order_by('-rating')
    elif sort_option == 'yeni':
        movies = movies.order_by('-release_date')
    elif sort_option == 'az':
        movies = movies.order_by('title')

    context = {
        'movies': movies,
        'cities': cities,
        'cinemas': cinemas,
        'all_genres': ['Aksiyon', 'Dram', 'Bilim Kurgu', 'Komedi', 'Korku', 'Animasyon'],
        'selected_city': selected_city,
        'selected_cinema': selected_cinema,
        'selected_date': selected_date,
        'current_max_price': price_max if price_max else 500,
        'global_max_price': 500,
    }

    if request.GET.get('ajax'):
        html = render_to_string('movies/partial_movie_list.html', context, request=request)
        return JsonResponse({'html': html})

    return render(request, 'movies/movie_list.html', context)

# --- 2. DETAY SAYFASI ---
def movie_detail(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    cities = City.objects.all()
    
    # 1. PARAMETRELERİ YAKALA (Hem GET hem POST'tan gelebilir)
    # Bu kısım "Hafıza" için kritik. Veri varsa integer'a çeviriyoruz.
    def get_id(val):
        return int(val) if val and val not in ['None', '', 'null'] else None

    selected_city_id = get_id(request.GET.get('city')) or get_id(request.POST.get('city'))
    selected_cinema_id = get_id(request.GET.get('cinema')) or get_id(request.POST.get('cinema'))
    selected_date = request.GET.get('date') or request.POST.get('date')

    # Tarih boşsa bugünü al, temizle
    if selected_date in [None, '', 'None', 'null']:
        selected_date = timezone.now().strftime('%Y-%m-%d')

    # Eğer sadece Sinema seçildiyse, Şehri otomatik bul
    if selected_cinema_id and not selected_city_id:
        try:
            cinema_obj = Cinema.objects.get(id=selected_cinema_id)
            selected_city_id = cinema_obj.city.id
        except Cinema.DoesNotExist:
            selected_cinema_id = None 

    # 2. VERİLERİ DOLDUR
    cinemas = []
    showtimes = []

    if selected_city_id:
        cinemas = Cinema.objects.filter(city_id=selected_city_id)

    # Seansları filtrele (Sinema ve Tarih seçiliyse)
    if selected_cinema_id and selected_date:
        showtimes = Showtime.objects.filter(
            movie=movie,
            hall__cinema_id=selected_cinema_id,
            start_time__date=selected_date,
            start_time__gte=timezone.now()
        ).order_by('hall__name', 'start_time')

    # 3. YORUM GÖNDERME İŞLEMİ (POST)
    if request.method == "POST" and 'review_submit' in request.POST:
        if request.user.is_authenticated:
            text = request.POST.get('review_text')
            rating = request.POST.get('rating')
            if text and rating:
                Review.objects.create(movie=movie, user=request.user, text=text, rating=int(rating))
                messages.success(request, "Yorumunuz başarıyla eklendi!")
                # Sayfayı yenile ama filtreleri koru
                params = f"?city={selected_city_id}&cinema={selected_cinema_id}&date={selected_date}"
                if request.GET.get('showtime'):
                    params += f"&showtime={request.GET.get('showtime')}"
                return redirect(request.path_info + params)
        else:
             return redirect('login')

    # 4. BİLET ALMA İŞLEMİ (POST) -> ÖDEMEYE YÖNLENDİRİR
    if request.method == "POST" and 'ticket_submit' in request.POST:
        if not request.user.is_authenticated:
            return redirect('login')
        
        seat_codes = request.POST.get('seats') # "A1,A2" gibi gelir
        showtime_id_post = request.GET.get('showtime') # URL'den seans ID'sini al
        
        if seat_codes and showtime_id_post:
            return redirect(f"/payment/?showtime={showtime_id_post}&seats={seat_codes}")

    # 5. CONTEXT HAZIRLIĞI
    reviews = Review.objects.filter(movie=movie).order_by('-created_at')

    context = {
        'movie': movie,
        'cities': cities,
        'cinemas': cinemas,
        'showtimes': showtimes,
        'reviews': reviews,
        # HTML'de "selected" yapmak için ID'leri gönderiyoruz
        'selected_city': selected_city_id,
        'selected_cinema': selected_cinema_id,
        'selected_date': selected_date,
    }

    # Eğer Seans Seçildiyse -> Dolu Koltukları Hesapla
    if request.GET.get('showtime'):
        try:
            showtime_obj = Showtime.objects.get(id=request.GET.get('showtime'))
            context['current_showtime'] = showtime_obj
            # Dolu koltukları "A1", "B3" formatında listeye çevir
            occupied_seats = []
            for t in Ticket.objects.filter(showtime=showtime_obj):
                occupied_seats.append(f"{t.seat.row}{t.seat.number}")
            context['occupied_list'] = occupied_seats
        except Showtime.DoesNotExist:
            pass

    return render(request, 'movies/movie_detail.html', context)

# --- 3. ÖDEME SAYFASI GÖRÜNÜMÜ ---
@login_required(login_url='login')
def payment_view(request):
    showtime_id = request.GET.get('showtime')
    seat_codes = request.GET.get('seats')
    
    if not showtime_id or not seat_codes:
        return redirect('movie_list')
        
    showtime = get_object_or_404(Showtime, id=showtime_id)
    seat_list = seat_codes.split(',')
    total_price = showtime.price * len(seat_list)
    
    context = {
        'showtime': showtime,
        'seat_list': seat_codes,     # Formda gizli input olarak kullanacağız
        'seat_display': ', '.join(seat_list), # Ekranda göstermek için
        'total_price': total_price
    }
    return render(request, 'movies/payment.html', context)


# --- 4. ÖDEMEYİ İŞLE VE BİLETİ KES (MAİL GÖNDERME BURADA) ---
@login_required(login_url='login')
def process_payment(request):
    if request.method == "POST":
        showtime_id = request.POST.get('showtime_id')
        seat_codes = request.POST.get('seats')
        
        showtime = get_object_or_404(Showtime, id=showtime_id)
        seat_list = seat_codes.split(',')
        purchased_seats = []
        
        # Biletleri Veritabanına Kaydet
        for code in seat_list:
            row = code[0]
            number = int(code[1:])
            try:
                seat = Seat.objects.get(hall=showtime.hall, row=row, number=number)
                if not Ticket.objects.filter(showtime=showtime, seat=seat).exists():
                    Ticket.objects.create(
                        user=request.user, 
                        showtime=showtime, 
                        seat=seat,
                        city=showtime.hall.cinema.city.name,
                        address="Online",
                        card_number="**** **** **** " + str(random.randint(1000,9999))
                    )
                    purchased_seats.append(f"{row}{number}")
            except:
                continue

        # Mail Gönder (Settings'deki bilgilerle)
        if purchased_seats:
            subject = f"Biletiniz Hazır: {showtime.movie.title}"
            message = f"""
            Sayın {request.user.username},
            
            Ödemeniz başarıyla alındı ve biletleriniz oluşturuldu.
            
            -------------------------------------
            Film:   {showtime.movie.title}
            Sinema: {showtime.hall.cinema.name}
            Salon:  {showtime.hall.name}
            Tarih:  {showtime.start_time.strftime('%d.%m.%Y')}
            Saat:   {showtime.start_time.strftime('%H:%M')}
            Koltuk: {', '.join(purchased_seats)}
            Tutar:  {showtime.price * len(purchased_seats)} TL
            -------------------------------------
            
            İyi seyirler dileriz!
            CineCore Ekibi
            """
            
            try:
                send_mail(
                    subject, 
                    message, 
                    settings.EMAIL_HOST_USER,  # Senin Gmailin (Gönderen)
                    [request.user.email],      # Müşterinin Maili (Alıcı)
                    fail_silently=False        # Hata varsa göster
                )
                messages.success(request, f"Ödeme başarılı! Biletler {request.user.email} adresine gönderildi.")
            
            except Exception as e:
                messages.warning(request, f"Bilet alındı fakat mail gönderilemedi. Hata: {e}")
            
            return redirect('profile')
            
    return redirect('movie_list')


# --- KULLANICI İŞLEMLERİ ---
def register_view(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('movie_list')
    else:
        form = CustomUserCreationForm()
    return render(request, 'movies/register.html', {'form': form})

def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            next_url = request.GET.get('next')
            if next_url: return redirect(next_url)
            return redirect('movie_list')
    else:
        form = AuthenticationForm()
    return render(request, 'movies/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('movie_list')

@login_required(login_url='login')
def profile_view(request):
    tickets = Ticket.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'movies/profile.html', {'tickets': tickets})

@login_required(login_url='login')
def cancel_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id, user=request.user)
    ticket.delete()
    messages.warning(request, "Bilet iptal edildi.")
    return redirect('profile')

def fetch_movies(request):
    return redirect('movie_list')