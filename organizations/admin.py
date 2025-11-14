from django.contrib import admin

from .models import DoctorService, Organization, Room, Service


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('name', 'inn', 'balance', 'owner_user')

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('name', 'organization')
    list_filter = ('organization',)

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'duration', 'price', 'room')
    list_filter = ('room',)

@admin.register(DoctorService)
class DoctorServiceAdmin(admin.ModelAdmin):
    list_display = ('doctor', 'service')
    list_filter = ('doctor', 'service')
