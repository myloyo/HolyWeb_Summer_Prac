from datetime import time, timedelta

import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework import status

from appointments.models import Appointment
from appointments.tasks import auto_cancel_unopened_shifts
from clinic_project.enums import AppointmentStatus, DoctorShiftStatus, TransactionType
from transactions.models import Transaction
from users.models import DoctorShift, PatientProfile


@pytest.mark.django_db
def test_create_appointment_success(authenticated_user_api_client, user, patient_profile, doctor, service, room, appointment_data):
    service.room = room
    service.save()
    url = reverse('create-appointment')

    response = authenticated_user_api_client.post(url, data=appointment_data)

    assert response.status_code == status.HTTP_201_CREATED
    assert Appointment.objects.count() == 1
    appointment = Appointment.objects.first()
    assert appointment.user == user
    assert Transaction.objects.filter(transaction_type=TransactionType.APPOINTMENT_PAYMENT).exists()
    patient_profile.refresh_from_db()
    assert patient_profile.balance == 1000


@pytest.mark.django_db
def test_create_appointment_insufficient_balance(authenticated_user_api_client, user, doctor, service, room,
                                                 appointment_data):
    PatientProfile.objects.create(user=user, balance=100)
    service.room = room
    service.save()
    url = reverse('create-appointment')

    response = authenticated_user_api_client.post(url, data=appointment_data)
    print(response.json())

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    response_data = response.json()
    if 'error' in response_data:
        assert 'Недостаточно средств' in response_data['error']
    elif 'non_field_errors' in response_data:
        assert any('Недостаточно средств' in msg for msg in response_data['non_field_errors'])
    else:
        assert False, f"Неожиданный формат ошибки: {response_data}"


@pytest.mark.django_db
def test_cancel_appointment_with_refund(authenticated_user_api_client, user, doctor, service, room):
    patient_profile = PatientProfile.objects.create(user=user, balance=0)
    future_date = timezone.now().date() + timedelta(days=2)
    appointment = Appointment.objects.create(
        user=user,
        doctor=doctor,
        service=service,
        room=room,
        date=future_date,
        time_start=time(10, 0),
        status=AppointmentStatus.PLANNED
    )
    url = reverse('cancel-appointment', args=[appointment.id])

    response = authenticated_user_api_client.patch(url, data={'reason': 'неудобное время'})

    assert response.status_code == status.HTTP_200_OK
    appointment.refresh_from_db()
    assert appointment.status == AppointmentStatus.CANCELED_BY_PATIENT
    patient_profile.refresh_from_db()
    assert patient_profile.balance == service.price
    assert Transaction.objects.filter(transaction_type=TransactionType.APPOINTMENT_REFUND).exists()


@pytest.mark.django_db
def test_cancel_appointment_without_refund(authenticated_user_api_client, user, doctor, service, room):
    patient_profile = PatientProfile.objects.create(user=user, balance=0)
    soon_date = (timezone.now() + timedelta(hours=12)).date()
    soon_time = (timezone.now() + timedelta(hours=12)).time()
    appointment = Appointment.objects.create(
        user=user,
        doctor=doctor,
        service=service,
        room=room,
        date=soon_date,
        time_start=soon_time,
        status=AppointmentStatus.PLANNED
    )
    url = reverse('cancel-appointment', args=[appointment.id])

    response = authenticated_user_api_client.patch(url, data={'reason': 'передумал'})

    assert response.status_code == status.HTTP_200_OK
    appointment.refresh_from_db()
    assert appointment.status == AppointmentStatus.CANCELED_BY_PATIENT
    patient_profile.refresh_from_db()
    assert patient_profile.balance == 0


@pytest.mark.django_db
def test_start_appointment(authenticated_doctor_api_client, doctor_user, doctor, service, room, user):
    appointment = Appointment.objects.create(
        user=user,
        doctor=doctor,
        service=service,
        room=room,
        date=timezone.now().date(),
        time_start=time(10, 0),
        status=AppointmentStatus.PLANNED
    )
    url = reverse('start_appointment', args=[appointment.id])

    response = authenticated_doctor_api_client.put(url)

    assert response.status_code == status.HTTP_200_OK
    appointment.refresh_from_db()
    assert appointment.status == AppointmentStatus.IN_PROGRESS


@pytest.mark.django_db
def test_end_appointment_with_protocol(authenticated_doctor_api_client, doctor_user, doctor, service, room, user):
    appointment = Appointment.objects.create(
        user=user,
        doctor=doctor,
        service=service,
        room=room,
        date=timezone.now().date(),
        time_start=time(10, 0),
        status=AppointmentStatus.IN_PROGRESS
    )
    url = reverse('end_appointment', args=[appointment.id])
    data = {'protocol': 'Пациент чувствует себя хорошо'}

    response = authenticated_doctor_api_client.put(url, data=data)

    assert response.status_code == status.HTTP_200_OK
    appointment.refresh_from_db()
    assert appointment.status == AppointmentStatus.COMPLETED
    assert appointment.protocol == 'Пациент чувствует себя хорошо'


@pytest.mark.django_db
def test_no_show_appointment(authenticated_doctor_api_client, doctor_user, doctor, service, room, user):
    appointment = Appointment.objects.create(
        user=user,
        doctor=doctor,
        service=service,
        room=room,
        date=timezone.now().date(),
        time_start=time(10, 0),
        status=AppointmentStatus.PLANNED
    )
    url = reverse('no_show_appointment', args=[appointment.id])

    response = authenticated_doctor_api_client.put(url)

    assert response.status_code == status.HTTP_200_OK
    appointment.refresh_from_db()
    assert appointment.status == AppointmentStatus.PATIENT_NO_SHOW


@pytest.mark.django_db
def test_manual_refund_by_doctor(authenticated_doctor_api_client, doctor, service, room, user):
    appointment = Appointment.objects.create(
        user=user,
        doctor=doctor,
        service=service,
        room=room,
        date=timezone.now().date() + timedelta(days=1),
        time_start=time(10, 0),
        status=AppointmentStatus.PLANNED
    )
    patient_profile = PatientProfile.objects.create(user=user, balance=0)
    url = reverse('cancel-by-organization', args=[appointment.id])
    data = {'reason': 'Отмена по медицинским показаниям'}

    response = authenticated_doctor_api_client.patch(url, data=data)

    assert response.status_code == status.HTTP_200_OK
    appointment.refresh_from_db()
    patient_profile.refresh_from_db()
    assert appointment.status == AppointmentStatus.CANCELED_BY_ORG
    assert patient_profile.balance == service.price
    assert Transaction.objects.filter(
        transaction_type=TransactionType.APPOINTMENT_REFUND,
        amount=service.price
    ).exists()


@pytest.mark.django_db
def test_manual_refund_by_owner(authenticated_owner_api_client, org_owner_user, organization, doctor, service, room,
                                user):
    organization.owner_user = org_owner_user
    organization.save()
    appointment = Appointment.objects.create(
        user=user,
        doctor=doctor,
        service=service,
        room=room,
        date=timezone.now().date() + timedelta(days=1),
        time_start=time(10, 0),
        status=AppointmentStatus.PLANNED
    )
    patient_profile = PatientProfile.objects.create(user=user, balance=0)
    url = reverse('cancel-by-organization', args=[appointment.id])
    data = {'reason': 'Отмена по организационным причинам'}

    response = authenticated_owner_api_client.patch(url, data=data)

    assert response.status_code == status.HTTP_200_OK
    appointment.refresh_from_db()
    patient_profile.refresh_from_db()
    assert appointment.status == AppointmentStatus.CANCELED_BY_ORG
    assert patient_profile.balance == service.price


@pytest.mark.django_db
def test_manual_refund_invalid_status(authenticated_doctor_api_client, doctor, service, room, user):
    appointment = Appointment.objects.create(
        user=user,
        doctor=doctor,
        service=service,
        room=room,
        date=timezone.now().date(),
        time_start=time(10, 0),
        status=AppointmentStatus.COMPLETED
    )

    url = reverse('cancel-by-organization', args=[appointment.id])
    data = {'reason': 'Попытка отмены'}

    response = authenticated_doctor_api_client.patch(url, data=data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert 'Эту запись нельзя отменить' in response.data['error']


@pytest.mark.django_db
def test_auto_cancel_unopened_shifts(mock_send_email, doctor, service, room, user):
    now = timezone.localtime()
    shift_start_time = now - timedelta(hours=2)
    doctor_shift = DoctorShift.objects.create(
        doctor=doctor,
        start_time=shift_start_time,
        status=DoctorShiftStatus.NOT_STARTED,
    )
    appointment_time = (now - timedelta(hours=1)).time()
    patient_profile = PatientProfile.objects.create(user=user, balance=0)
    appointment = Appointment.objects.create(
        doctor=doctor,
        user=user,
        service=service,
        room=room,
        date=now.date(),
        time_start=appointment_time,
        status=AppointmentStatus.PLANNED,
    )
    print(f"Shift date: {doctor_shift.start_time.date()}, {doctor_shift.start_time}")
    print(f"Appointment date: {appointment.date}, {appointment.time_start}")

    auto_cancel_unopened_shifts()

    appointment.refresh_from_db()
    assert appointment.status == AppointmentStatus.CANCELED_BY_ORG, \
        f"Статус записи: {appointment.status}, ожидалось: {AppointmentStatus.CANCELED_BY_ORG}"
    assert appointment.cancel_reason == "Врач не открыл смену"
    assert appointment.canceled_at is not None
    patient_profile.refresh_from_db()
    assert patient_profile.balance == service.price
    transaction_obj = Transaction.objects.filter(user=user).first()
    assert transaction_obj is not None
    assert transaction_obj.amount == service.price
    assert transaction_obj.transaction_type == TransactionType.APPOINTMENT_REFUND
    mock_send_email.assert_called_once_with(user.email, appointment.id)
