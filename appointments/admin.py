from django.contrib import admin

from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'doctor', 'service', 'room', 'date', 'time_start', 'status', 'created_at')
    list_filter = ('doctor', 'service', 'room', 'date', 'status')
    search_fields = ('user__username', 'doctor__user__username')
