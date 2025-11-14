from datetime import datetime, timedelta

from django.contrib.auth.models import User
from django.db import models

from clinic_project.enums import AppointmentStatus
from organizations.models import Room, Service
from users.models import DoctorProfile


class Appointment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appointments')
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE, related_name='appointments')
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    date = models.DateField()
    time_start = models.TimeField()
    time_end = models.TimeField()
    status = models.CharField(max_length=30, choices=AppointmentStatus, default=AppointmentStatus.PLANNED)
    cancel_reason = models.CharField(max_length=500, null=True, blank=True)
    canceled_at = models.DateTimeField(null=True, blank=True)
    protocol = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.date} {self.time_start} — {self.doctor} для {self.user}"

    def save(self, *args, **kwargs):
        if not self.pk:
            start_datetime = datetime.combine(self.date, self.time_start)
            duration = timedelta(minutes=self.service.duration)
            self.time_end = (start_datetime + duration).time()
        super().save(*args, **kwargs)
