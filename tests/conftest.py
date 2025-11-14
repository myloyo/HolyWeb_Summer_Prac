from datetime import timedelta

import pytest
from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APIClient

from clinic_project.enums import DoctorShiftStatus
from organizations.models import DoctorService, Organization, Room, Service
from users.models import DoctorProfile, DoctorShift, PatientProfile


@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def user(db):
    return User.objects.create_user(username='testuser', password='testpass')

@pytest.fixture
def doctor_user(db):
    return User.objects.create_user(username='docuser', password='docpass')

@pytest.fixture
def org_owner_user(db):
    return User.objects.create_user(username='owneruser', password='ownerpass')

@pytest.fixture
def organization(org_owner_user):
    return Organization.objects.create(name="TestOrg", owner_user=org_owner_user)

@pytest.fixture
def room(organization):
    return Room.objects.create(name='101', organization=organization)

@pytest.fixture
def doctor(doctor_user, organization):
    return DoctorProfile.objects.create(user=doctor_user, organization=organization)

@pytest.fixture
def service(doctor, room):
    service = Service.objects.create(
        name='Консультация',
        duration=60,
        price=1000,
        room=room
    )
    DoctorService.objects.create(doctor=doctor, service=service)
    return service

@pytest.fixture
def patient_profile(user):
    return PatientProfile.objects.create(user=user, balance=2000)

@pytest.fixture
def appointment_data(doctor, service):
    today = timezone.now().date()
    next_day = today + timedelta(days=1)
    while next_day.weekday() >= 5:
        next_day += timedelta(days=1)
    return {
        'doctor_id': doctor.id,
        'service_id': service.id,
        'date': next_day.isoformat(),
        'time_start': '10:00'
    }

@pytest.fixture
def authenticated_user_api_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client

@pytest.fixture
def authenticated_doctor_api_client(api_client, doctor_user):
    api_client.force_authenticate(user=doctor_user)
    return api_client

@pytest.fixture
def authenticated_owner_api_client(api_client, org_owner_user):
    api_client.force_authenticate(user=org_owner_user)
    return api_client

@pytest.fixture
def mock_send_email(mocker):
    return mocker.patch('appointments.email_tasks.send_cancellation_email_task.delay')

@pytest.fixture
def doctor_shift(doctor):
    now = timezone.localtime()
    start_time = now - timedelta(hours=2)  # 2 часа назад
    return DoctorShift.objects.create(
        doctor=doctor,
        start_time=start_time,
        status=DoctorShiftStatus.NOT_STARTED
    )

@pytest.fixture(scope="session")
def celery_config():
    return {
        # "broker_url": "redis://localhost:6379/0",
        # "result_backend": "redis://localhost:6379/1",
        "task_always_eager": True,
        "task_eager_propagates": True,
    }
