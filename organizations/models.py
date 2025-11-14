from django.contrib.auth.models import User
from django.db import models


class Organization(models.Model):
    name = models.CharField(max_length=255)
    address = models.TextField()
    inn = models.CharField(max_length=10, unique=True)
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    owner_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_organizations')

    def __str__(self):
        return self.name

class Room(models.Model):
    name = models.CharField(max_length=255)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='rooms')

    def __str__(self):
        return f"{self.name} ({self.organization.name})"

class Service(models.Model):
    name = models.CharField(max_length=255)
    duration = models.IntegerField(help_text="Длительность в минутах")
    price = models.DecimalField(max_digits=10, decimal_places=2)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='services')

    def __str__(self):
        return self.name

class DoctorService(models.Model):
    doctor = models.ForeignKey('users.DoctorProfile', on_delete=models.CASCADE, related_name='services')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='doctors')

    class Meta:
        unique_together = ('doctor', 'service')

    def __str__(self):
        return f'{self.doctor} - {self.service}'
