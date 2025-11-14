from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from appointments.models import Appointment
from clinic_project.enums import AppointmentStatus, DoctorShiftStatus, TransactionType
from organizations.models import Organization
from transactions.models import Transaction

from .models import DoctorProfile, DoctorShift, PatientProfile


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'password']
        extra_kwargs = { 'username': {'validators': []}}


class PatientProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer()

    class Meta:
        model = PatientProfile
        fields = ['id', 'user', 'balance']

    def create(self, validated_data):
        user_data = validated_data.pop('user')

        if User.objects.filter(username=user_data['username']).exists():
            raise serializers.ValidationError(
                {"username": "Пользователь с таким именем уже существует"}
            )

        user = User.objects.create_user(
            username=user_data['username'],
            password=user_data['password'],
            first_name=user_data.get('first_name', ''),
            last_name=user_data.get('last_name', ''),
            email=user_data.get('email', '')
        )

        return PatientProfile.objects.create(user=user, **validated_data)


class DoctorProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer()
    organization_id = serializers.PrimaryKeyRelatedField(
        queryset=Organization.objects.all(),
        source='organization',
        write_only=True
    )

    class Meta:
        model = DoctorProfile
        fields = ['id', 'user', 'organization', 'organization_id', 'is_active']
        read_only_fields = ['organization']

    def create(self, validated_data):
        user_data = validated_data.pop('user')
        organization = validated_data.pop('organization')

        if User.objects.filter(username=user_data['username']).exists():
            raise serializers.ValidationError(
                {"username": "Пользователь с таким именем уже существует"}
            )

        user = User.objects.create_user(
            username=user_data['username'],
            password=user_data['password'],
            first_name=user_data.get('first_name', ''),
            last_name=user_data.get('last_name', ''),
            email=user_data.get('email', '')
        )

        return DoctorProfile.objects.create(user=user, organization=organization, **validated_data)

class UserProfileSerializer(serializers.ModelSerializer):
    patient_profile = PatientProfileSerializer(read_only=True)
    doctor_profile = DoctorProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'patient_profile', 'doctor_profile']


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True)


class StartShiftSerializer(serializers.ModelSerializer):
    date = serializers.DateField(required=False)

    class Meta:
        model = DoctorShift
        fields = ['doctor', 'date']

    def create(self, validated_data):
        doctor = validated_data['doctor']
        date = validated_data.get('date', timezone.now().date())

        existing_shift = DoctorShift.objects.filter(doctor=doctor, date=date).first()

        if existing_shift:
            if existing_shift.status == 'at_work':
                raise serializers.ValidationError("Смена уже начата.")
            if existing_shift.status == 'ended':
                raise serializers.ValidationError("Смена уже завершена.")
            if existing_shift.status == 'day_off':
                raise serializers.ValidationError("Нельзя начать смену: этот день отмечен как выходной.")

            raise serializers.ValidationError(f"Невозможно начать смену: недопустимый статус {existing_shift.status}")

        return DoctorShift.objects.create(
            doctor=doctor,
            date=date,
            status=DoctorShiftStatus.AT_WORK,
            start_time=timezone.now()
        )



class EndShiftSerializer(serializers.ModelSerializer):
    date = serializers.DateField(required=False)

    class Meta:
        model = DoctorShift
        fields = ['doctor', 'date']

    def update(self, instance, validated_data):
        if instance.status != DoctorShiftStatus.AT_WORK:
            raise serializers.ValidationError("Смена ещё не начата или уже завершена.")
        instance.status = DoctorShiftStatus.ENDED
        instance.end_time = timezone.now()
        instance.save()
        return instance


class DayOffShiftSerializer(serializers.ModelSerializer):
    class Meta:
        model = DoctorShift
        fields = ['doctor', 'date']

    @transaction.atomic
    def create(self, validated_data):
        doctor = validated_data['doctor']
        date = validated_data.get('date', timezone.now().date())

        existing_shift = DoctorShift.objects.filter(doctor=doctor, date=date).first()

        if existing_shift:
            if existing_shift.status == DoctorShiftStatus.DAY_OFF:
                return existing_shift
            raise serializers.ValidationError("Невозможно установить выходной: смена уже началась или завершена.")

        shift = DoctorShift.objects.create(
            doctor=doctor,
            date=date,
            status=DoctorShiftStatus.DAY_OFF
        )

        appointments = Appointment.objects.select_related('user', 'service').filter(
            doctor=doctor,
            date=date,
            status=AppointmentStatus.PLANNED
        )

        for app in appointments:
            app.status = AppointmentStatus.CANCELED_BY_ORG
            app.canceled_at = timezone.now()
            app.cancel_reason = 'Выходной день врача'
            app.save()

            patient_profile = app.user.patient_profile
            refund_amount = app.service.price

            Transaction.objects.create(
                user=app.user,
                organization=doctor.organization,
                appointment=app,
                amount=refund_amount,
                transaction_type=TransactionType.APPOINTMENT_REFUND,
                reason=f'Возврат за отменённую запись от {date}'
            )

            patient_profile.balance += refund_amount
            patient_profile.save()

        return shift


class SimpleLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Пользователь с таким email не найден.")
        return value

    def save(self, **kwargs):
        email = self.validated_data['email']
        user = User.objects.get(email=email)
        refresh = RefreshToken.for_user(user)
        return {
            'user_id': user.id,
            'email': user.email,
            'access_token': str(refresh.access_token),
            'refresh_token': str(refresh)
        }
