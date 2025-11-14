import logging
from datetime import datetime, timedelta

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, mixins, status
from rest_framework.generics import GenericAPIView, ListAPIView, RetrieveAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from clinic_project.enums import AppointmentStatus, TransactionType
from organizations.models import Service
from transactions.models import Transaction
from users.models import DoctorProfile, PatientProfile

from .email_tasks import send_cancellation_email_task
from .models import Appointment
from .permissions import IsDoctorOrOrganizationOwner
from .serializers import (
    AppointmentEndSerializer,
    AppointmentNoShowSerializer,
    AppointmentSerializer,
    AppointmentStartSerializer,
    CancelAppointmentSerializer,
    CreateAppointmentSerializer,
)
from .swagger_docs import (
    swagger_appointment_detail,
    swagger_cancel_appointment,
    swagger_create_appointment,
    swagger_doctor_appointments,
    swagger_end_appointment,
    swagger_manual_refund_appointment,
    swagger_no_show_appointment,
    swagger_patient_appointments,
    swagger_start_appointment,
)

logger = logging.getLogger(__name__)


class AppointmentScheduleView(generics.ListAPIView):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['doctor', 'service', 'date']


class CreateAppointmentView(APIView):
    @swagger_create_appointment()
    @transaction.atomic
    def post(self, request):
        serializer = CreateAppointmentSerializer(data=request.data)
        if serializer.is_valid():
            try:
                doctor_id = serializer.validated_data['doctor_id']
                service_id = serializer.validated_data['service_id']
                date = serializer.validated_data['date']
                time_start = serializer.validated_data['time_start']

                doctor = get_object_or_404(DoctorProfile, id=doctor_id)
                service = get_object_or_404(Service, id=service_id)
                patient_profile = get_object_or_404(PatientProfile, user=request.user)

                if patient_profile.balance < service.price:
                    return Response({
                        'error': 'Недостаточно средств на балансе'
                    }, status=status.HTTP_400_BAD_REQUEST)

                start_datetime = datetime.combine(date, time_start)
                duration = timedelta(minutes=service.duration)
                time_end = (start_datetime + duration).time()

                existing_appointment = Appointment.objects.filter(
                    doctor=doctor,
                    date=date,
                    time_start__lt=time_end,
                    time_end__gt=time_start
                ).exclude(
                    status__in=[
                        AppointmentStatus.CANCELED_BY_PATIENT,
                        AppointmentStatus.CANCELED_BY_ORG,
                        AppointmentStatus.COMPLETED
                    ]
                ).exists()

                if existing_appointment:
                    return Response({
                        'error': 'Это время уже занято'
                    }, status=status.HTTP_400_BAD_REQUEST)

                appointment = Appointment.objects.create(
                    user=request.user,
                    doctor=doctor,
                    service=service,
                    room=service.room,
                    date=date,
                    time_start=time_start,
                    time_end=time_end,
                    status=AppointmentStatus.PLANNED
                )

                patient_profile.balance -= service.price
                patient_profile.save()

                Transaction.objects.create(
                    user=request.user,
                    organization=doctor.organization,
                    appointment=appointment,
                    amount=-service.price,
                    transaction_type=TransactionType.APPOINTMENT_PAYMENT,
                    reason=f'Оплата записи на прием {appointment}'
                )

                return Response({
                    'message': 'Запись на прием создана успешно',
                    'appointment': AppointmentSerializer(appointment).data,
                    'remaining_balance': patient_profile.balance
                }, status=status.HTTP_201_CREATED)

            except Exception as e:
                logger.error(f"Ошибка при создании записи: {str(e)}", exc_info=True)
                return Response({
                    'error': 'Ошибка при создании записи на прием'
                }, status=status.HTTP_400_BAD_REQUEST)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PatientAppointmentsView(ListAPIView):
    serializer_class = AppointmentSerializer
    @swagger_patient_appointments()

    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_queryset(self):
        return Appointment.objects.filter(user=self.request.user).order_by('-date', '-time_start')


class DoctorAppointmentsView(ListAPIView):
    serializer_class = AppointmentSerializer
    @swagger_doctor_appointments()

    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_queryset(self):
        try:
            doctor_profile = DoctorProfile.objects.get(user=self.request.user)
            return Appointment.objects.filter(doctor=doctor_profile).order_by('-date', '-time_start')
        except DoctorProfile.DoesNotExist:
            return Appointment.objects.none()


class AppointmentDetailView(RetrieveAPIView):
    serializer_class = AppointmentSerializer
    queryset = Appointment.objects.all()
    lookup_url_kwarg = 'id'
    @swagger_appointment_detail()

    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_queryset(self):
        user = self.request.user
        try:
            doctor_profile = DoctorProfile.objects.get(user=user)
            return Appointment.objects.filter(doctor=doctor_profile)
        except DoctorProfile.DoesNotExist:
            return Appointment.objects.filter(user=user)


class CancelAppointmentView(APIView):
    @swagger_cancel_appointment()
    @transaction.atomic
    def patch(self, request, appointment_id):
        serializer = CancelAppointmentSerializer(data=request.data)
        if serializer.is_valid():
            try:
                appointment = get_object_or_404(Appointment, id=appointment_id, user=request.user)

                if appointment.status not in [AppointmentStatus.PLANNED, AppointmentStatus.IN_PROGRESS]:
                    return Response({
                        'error': 'данную запись нельзя отменить'
                    }, status=status.HTTP_400_BAD_REQUEST)

                appointment.status = AppointmentStatus.CANCELED_BY_PATIENT
                appointment.cancel_reason = serializer.validated_data.get('reason', '')
                appointment.canceled_at = timezone.now()
                appointment.save()

                patient_profile = get_object_or_404(PatientProfile, user=request.user)

                appointment_datetime = timezone.make_aware(
                    datetime.combine(appointment.date, appointment.time_start)
                )

                if timezone.now() + timedelta(hours=24) <= appointment_datetime:
                    refund_amount = appointment.service.price
                else:
                    refund_amount = 0

                patient_profile.balance += refund_amount
                patient_profile.save()

                Transaction.objects.create(
                    user=request.user,
                    organization=appointment.doctor.organization,
                    appointment=appointment,
                    amount=refund_amount,
                    transaction_type=TransactionType.APPOINTMENT_REFUND,
                    reason=f'Возврат средств за отмененную запись {appointment}'
                )

                send_cancellation_email_task(
                    patient_email=appointment.user.email,
                    appointment_id=appointment.id,
                )

                return Response({
                    'message': 'Запись отменена успешно',
                    'refund_amount': refund_amount,
                    'new_balance': patient_profile.balance
                })
                    
            except Exception as e:
                print(f"Ошибка при отмене записи: {e}")
                return Response({
                    'error': 'Ошибка при отмене записи'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class StartAppointmentView(mixins.UpdateModelMixin, GenericAPIView):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentStartSerializer

    @swagger_start_appointment()
    def put(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)


class EndAppointmentView(mixins.UpdateModelMixin, GenericAPIView):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentEndSerializer

    @swagger_end_appointment()
    def put(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)


class NoShowAppointmentView(mixins.UpdateModelMixin, GenericAPIView):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentNoShowSerializer

    @swagger_no_show_appointment()
    def put(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)


class OrganizationCancelAppointmentView(APIView):
    serializer_class = CancelAppointmentSerializer
    permission_classes = [IsDoctorOrOrganizationOwner]

    @swagger_manual_refund_appointment()
    @transaction.atomic
    def patch(self, request, appointment_id):
        appointment = get_object_or_404(Appointment, id=appointment_id)

        self.check_object_permissions(request, appointment)

        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        if appointment.status not in [AppointmentStatus.PLANNED, AppointmentStatus.IN_PROGRESS]:
            return Response({'error': 'Эту запись нельзя отменить'}, status=status.HTTP_400_BAD_REQUEST)

        appointment.status = AppointmentStatus.CANCELED_BY_ORG
        appointment.cancel_reason = serializer.validated_data.get('reason', 'Отмена по инициативе организации')
        appointment.canceled_at = timezone.now()
        appointment.save()

        patient_profile = get_object_or_404(PatientProfile, user=appointment.user)
        refund_amount = appointment.service.price
        patient_profile.balance += refund_amount
        patient_profile.save()

        Transaction.objects.create(
            user=appointment.user,
            organization=appointment.doctor.organization,
            appointment=appointment,
            amount=refund_amount,
            transaction_type=TransactionType.APPOINTMENT_REFUND,
            reason=f'Возврат средств за отмену {appointment} организацией/врачом'
        )

        send_cancellation_email_task(
            patient_email=appointment.user.email,
            appointment_id=appointment.id,
        )

        return Response({
            'message': 'Запись отменена, средства возвращены',
            'refund_amount': refund_amount,
            'new_balance': patient_profile.balance
        })

