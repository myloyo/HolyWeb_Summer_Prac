import pytest
from django.urls import reverse
from rest_framework import status

from organizations.models import DoctorService, Organization, Room, Service


@pytest.mark.django_db
def test_create_organization(authenticated_owner_api_client, org_owner_user):
    url = reverse('organization_list_create')
    data = {
        'name': 'Новая клиника',
        'address': 'ул. Тестовая, 123',
        'inn': '1234567890'
    }

    response = authenticated_owner_api_client.post(url, data=data)

    assert response.status_code == status.HTTP_201_CREATED
    assert Organization.objects.filter(name='Новая клиника').exists()
    org = Organization.objects.get(name='Новая клиника')
    assert org.owner_user == org_owner_user


@pytest.mark.django_db
def test_delete_organization(authenticated_owner_api_client, organization, org_owner_user):
    organization.owner_user = org_owner_user
    organization.save()
    url = reverse('organization_detail', args=[organization.id])

    response = authenticated_owner_api_client.delete(url)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Organization.objects.filter(id=organization.id).exists()


# Комнаты
@pytest.mark.django_db
def test_create_room(authenticated_owner_api_client, organization, org_owner_user):
    organization.owner_user = org_owner_user
    organization.save()
    url = reverse('room_list_create')
    data = {
        'name': 'Кабинет 202',
        'organization_id': organization.id
    }

    response = authenticated_owner_api_client.post(url, data=data)

    assert response.status_code == status.HTTP_201_CREATED
    room = Room.objects.get(name='Кабинет 202')
    assert room.organization == organization


@pytest.mark.django_db
def test_delete_room(authenticated_owner_api_client, room, org_owner_user):
    room.organization.owner_user = org_owner_user
    room.organization.save()
    url = reverse('room_detail', args=[room.id])

    response = authenticated_owner_api_client.delete(url)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Room.objects.filter(id=room.id).exists()


# Услуги
@pytest.mark.django_db
def test_create_service(authenticated_owner_api_client, room, org_owner_user):
    room.organization.owner_user = org_owner_user
    room.organization.save()
    url = reverse('service_list_create')
    data = {
        'name': 'УЗИ',
        'duration': 30,
        'price': 1500,
        'room_id': room.id
    }

    response = authenticated_owner_api_client.post(url, data=data)

    assert response.status_code == status.HTTP_201_CREATED
    service = Service.objects.get(name='УЗИ')
    assert service.room == room


@pytest.mark.django_db
def test_add_service_to_doctor(authenticated_owner_api_client, doctor, org_owner_user):
    org_owner_user.is_superuser = True
    org_owner_user.save()
    new_room = Room.objects.create(name='Test Room', organization=doctor.organization)
    new_service = Service.objects.create(name='Unique Service', duration=30, price=100, room=new_room)
    url = reverse('doctor-services', kwargs={'doctor_id': doctor.id})
    data = {'service_id': new_service.id}

    response = authenticated_owner_api_client.post(url, data=data)

    assert response.status_code == status.HTTP_201_CREATED
    assert DoctorService.objects.filter(doctor=doctor, service=new_service).exists()
