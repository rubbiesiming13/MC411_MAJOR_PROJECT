from django.contrib import admin
from .models import FlightData, Booking

@admin.register(FlightData)
class FlightDataAdmin(admin.ModelAdmin):
    list_display = ('airline', 'route', 'price', 'departure_date')
    search_fields = ('airline', 'route')
    list_filter = ('airline',)

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'email', 'booking_date', 'status')
    search_fields = ('name', 'email', 'route')
    list_filter = ('status',)