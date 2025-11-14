from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone

from clinic_project.enums import DoctorShiftStatus


class PatientProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient_profile')
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"Пациент: {self.user.get_full_name()} (Баланс: {self.balance})"

class DoctorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile')
    organization = models.ForeignKey('organizations.Organization', on_delete=models.CASCADE, related_name='doctors')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Врач: {self.user.get_full_name()} ({self.organization.name})"

class DoctorShift(models.Model):
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE, related_name='shifts')
    date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=20, choices=DoctorShiftStatus.choices, default=DoctorShiftStatus.NOT_STARTED)
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('doctor', 'date')

    def __str__(self):
        return f"{self.doctor} — {self.date} — {self.get_status_display()}"

