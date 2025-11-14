from django.contrib import admin

from .models import DoctorProfile, DoctorShift, PatientProfile


@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'balance')

@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'organization', 'is_active')
    list_filter = ('organization', 'is_active')

@admin.register(DoctorShift)
class DoctorShift(admin.ModelAdmin):
    list_display = ('doctor', 'date', 'status','start_time','end_time')

