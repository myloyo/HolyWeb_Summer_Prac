from datetime import datetime, timedelta

from django.utils import timezone
from rest_framework import serializers

from clinic_project.enums import AppointmentStatus, ClinicWorkHours
from organizations.models import DoctorService, Service
from users.models import DoctorProfile

from .email_tasks import send_protocol_email_task
from .models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source='doctor.user.get_full_name', read_only=True)
    patient_name = serializers.CharField(source='user.get_full_name', read_only=True)
    service_name = serializers.CharField(source='service.name', read_only=True)
    room_name = serializers.CharField(source='room.name', read_only=True)

    class Meta:
        model = Appointment
        fields = ['id', 'user', 'doctor', 'doctor_name', 'patient_name', 'service',
                  'service_name', 'room', 'room_name', 'date', 'time_start', 'status',
                  'cancel_reason', 'canceled_at', 'protocol', 'created_at']
        read_only_fields = ['id', 'created_at', 'canceled_at']


class CreateAppointmentSerializer(serializers.Serializer):
    doctor_id = serializers.IntegerField()
    service_id = serializers.IntegerField()
    date = serializers.DateField()
    time_start = serializers.TimeField()

    def validate(self, data):
        today = timezone.now().date()
        now = timezone.now().time()

        try:
            service = Service.objects.get(id=data['service_id'])
        except Service.DoesNotExist:
            raise serializers.ValidationError("Услуга не найдена")

        try:
            doctor = DoctorProfile.objects.get(id=data['doctor_id'])
        except DoctorProfile.DoesNotExist:
            raise serializers.ValidationError("Врач не найден")

        if not DoctorService.objects.filter(
                doctor_id=doctor.id,
                service_id=service.id
        ).exists():
            raise serializers.ValidationError("Эта услуга недоступна данному врачу")

        appointment_date = data['date']
        appointment_time = data['time_start']

        max_future_date = today + timedelta(days=30)
        if appointment_date > max_future_date:
            raise serializers.ValidationError("Нельзя записываться более чем на месяц вперед")

        if appointment_date < today:
            raise serializers.ValidationError("Нельзя записаться на прошедшую дату")

        weekday = appointment_date.weekday()
        if weekday >= 5:
            raise serializers.ValidationError("Клиника не работает по выходным")

        if appointment_date == today and appointment_time < now:
            raise serializers.ValidationError("Нельзя записаться на прошедшее время")

        if appointment_time < ClinicWorkHours.WORK_START or appointment_time >= ClinicWorkHours.WORK_END:
            raise serializers.ValidationError("Клиника работает с 9:00 до 18:00")

        if ClinicWorkHours.LUNCH_START <= appointment_time < ClinicWorkHours.LUNCH_END:
            raise serializers.ValidationError("Обеденный перерыв с 12:00 до 13:00")

        service_duration = service.duration
        start_datetime = datetime.combine(appointment_date, appointment_time)
        end_datetime = start_datetime + timedelta(minutes=service_duration)
        end_time = end_datetime.time()

        if end_time > ClinicWorkHours.WORK_END:
            raise serializers.ValidationError("Услуга не помещается в рабочее время")

        if appointment_time < ClinicWorkHours.LUNCH_END and end_time > ClinicWorkHours.LUNCH_START:
            raise serializers.ValidationError("Время приема попадает на обеденный перерыв")

        return data


class CancelAppointmentSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=500, required=False, allow_blank=True)


class AppointmentStartSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ['status']

    def validate(self, attrs):
        if self.instance.status != AppointmentStatus.PLANNED:
            raise serializers.ValidationError("Прием уже начат или завершён.")
        return attrs

    def update(self, instance, validated_data):
        instance.status = AppointmentStatus.IN_PROGRESS
        instance.save(update_fields=['status'])
        return instance


class AppointmentEndSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ['status', 'protocol']

    def validate(self, attrs):
        if self.instance.status != AppointmentStatus.IN_PROGRESS:
            raise serializers.ValidationError("Прием ещё не начат.")
        if not attrs.get('protocol'):
            raise serializers.ValidationError("Необходимо указать протокол.")
        return attrs

    def update(self, instance, validated_data):
        instance.status = AppointmentStatus.COMPLETED
        instance.protocol = validated_data['protocol']
        instance.save(update_fields=['status', 'protocol'])
        if instance.user.email:
            send_protocol_email_task(
                patient_email=instance.user.email,
                appointment_id=instance.appointment.id
            )
        return instance


class AppointmentNoShowSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ['status']

    def validate(self, attrs):
        if self.instance.status != AppointmentStatus.PLANNED:
            raise serializers.ValidationError("Отметка о неявке доступна только для запланированных приёмов.")
        return attrs

    def update(self, instance, validated_data):
        instance.status = AppointmentStatus.PATIENT_NO_SHOW
        instance.save(update_fields=['status'])
        return instance
