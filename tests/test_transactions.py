import pytest
from django.urls import reverse
from rest_framework import status

from clinic_project.enums import TransactionType
from transactions.models import Transaction
from users.models import PatientProfile


@pytest.mark.django_db
def test_balance_top_up_success(authenticated_user_api_client, user):
    patient = PatientProfile.objects.create(user=user, balance=500)

    url = reverse('balance-top-up')

    response = authenticated_user_api_client.post(url, {'amount': '250.50'}, format='json')

    assert response.status_code == status.HTTP_201_CREATED
    patient.refresh_from_db()
    assert patient.balance == 750.50
    assert Transaction.objects.filter(user=user, transaction_type=TransactionType.BALANCE_TOP_UP).count() == 1


@pytest.mark.django_db
def test_balance_top_up_negative_amount(authenticated_user_api_client, user):
    PatientProfile.objects.create(user=user, balance=100)
    url = reverse('balance-top-up')

    response = authenticated_user_api_client.post(url, {'amount': '-50.00'}, format='json')

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert 'amount' in response.data
    assert Transaction.objects.count() == 0

@pytest.mark.django_db
def test_balance_top_up_too_small_amount(authenticated_user_api_client, user):
    PatientProfile.objects.create(user=user, balance=100)
    url = reverse('balance-top-up')

    response = authenticated_user_api_client.post(url, {'amount': '0.0000001'}, format='json')

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert 'amount' in response.data
    assert Transaction.objects.count() == 0

