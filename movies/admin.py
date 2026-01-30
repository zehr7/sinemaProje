from django.contrib import admin
from .models import Movie, Hall, Showtime, Seat, Ticket, Review

# Seansları daha rahat yönetmek için özel görünüm
class ShowtimeAdmin(admin.ModelAdmin):
    list_display = ('movie', 'hall', 'start_time', 'price') # Listede bu bilgiler görünsün
    list_filter = ('start_time', 'hall') # Yanda filtreleme çubuğu çıksın
    search_fields = ('movie__title',) # Film adına göre arama yapılsın

class TicketAdmin(admin.ModelAdmin):
    list_display = ('user', 'showtime', 'seat', 'created_at')

admin.site.register(Movie)
admin.site.register(Hall)
admin.site.register(Showtime, ShowtimeAdmin)
admin.site.register(Seat)
admin.site.register(Ticket, TicketAdmin)
admin.site.register(Review)