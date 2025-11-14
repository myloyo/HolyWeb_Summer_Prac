from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework import status

from users.models import DoctorProfile, DoctorShift, PatientProfile


# Пациенты
@pytest.mark.django_db
def test_create_patient(authenticated_owner_api_client):
    url = reverse('patient_list_create')
    data = {
        'user': {
        'username': 'testuser',
        'first_name': 'Name',
        'last_name': 'Surname',
        'email': 'user@mail.com',
        'password': 'testpass',
        },
        'balance': 5000,
    }

    response = authenticated_owner_api_client.post(url, data=data, format='json')

    assert response.status_code == status.HTTP_201_CREATED
    user_id = response.data['user']['id']
    assert PatientProfile.objects.filter(user_id=user_id).exists()


@pytest.mark.django_db
def test_create_doctor(authenticated_owner_api_client, organization, org_owner_user):
    organization.owner_user = org_owner_user
    organization.save()
    url = reverse('doctor_list_create')
    data = {
        'user':{
            "username": "testuser",
            "first_name": "Name",
            "last_name": "Surname",
            "email": "user@mail.com",
            "password": "testpass",
        },
        "organization_id": 1,
        "is_active": True
    }

    response = authenticated_owner_api_client.post(url, data=data, format='json')

    assert response.status_code == status.HTTP_201_CREATED
    user_id = response.data['user']['id']
    assert DoctorProfile.objects.filter(user_id=user_id).exists()


# Смена пароля
@pytest.mark.django_db
def test_change_password(authenticated_user_api_client, user):
    url = reverse('change-password')
    data = {
        'old_password': 'testpass',
        'new_password': 'newsecurepass123'
    }

    response = authenticated_user_api_client.post(url, data=data)

    assert response.status_code == status.HTTP_200_OK
    user.refresh_from_db()
    assert user.check_password('newsecurepass123')


# Смены доктора
@pytest.mark.django_db
def test_start_doctor_shift(authenticated_doctor_api_client, doctor):
    url = reverse('start-shift', args=[doctor.id])

    response = authenticated_doctor_api_client.post(url, data={'doctor': doctor.id, 'date': timezone.now().date().isoformat()})

    assert response.status_code == status.HTTP_201_CREATED
    assert DoctorShift.objects.filter(doctor=doctor, date=timezone.now().date()).exists()


@pytest.mark.django_db
def test_end_doctor_shift(authenticated_doctor_api_client, doctor):
    shift = DoctorShift.objects.create(
        doctor=doctor,
        date=timezone.now().date(),
        status='at_work',
        start_time=timezone.now() - timedelta(hours=1)
    )
    url = reverse('end-shift', args=[doctor.id])

    response = authenticated_doctor_api_client.put(url, data={'doctor': doctor.id, 'date': timezone.now().date().isoformat()}, format='json')

    # print('Status code:', response.status_code)
    # print('Response data:', response.data)

    assert response.status_code == status.HTTP_200_OK
    shift.refresh_from_db()
    assert shift.status == 'ended'
    assert shift.end_time is not None