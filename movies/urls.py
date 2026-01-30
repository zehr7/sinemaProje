from django.urls import path
from . import views

urlpatterns = [
    # Ana Sayfa
    path('', views.movie_list, name='movie_list'),
    
    # Detay Sayfası
    path('movie/<int:movie_id>/', views.movie_detail, name='movie_detail'),
    
    # Veri Çekme (Sihirli Link)
    path('fetch/', views.fetch_movies, name='fetch_movies'),
    
    # Kullanıcı İşlemleri
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # --- İŞTE EKSİK OLAN SATIR BU ---
    path('profile/', views.profile_view, name='profile'),
    path('profile/', views.profile_view, name='profile'),
    path('cancel/<int:ticket_id>/', views.cancel_ticket, name='cancel_ticket'),

    # Ödeme Sayfasına Git
    path('payment/', views.payment_view, name='payment_view'),
    
    # Ödemeyi İşle (Arka Plan)
    path('process-payment/', views.process_payment, name='process_payment'),
]