from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from clinic_project.enums import TransactionType
from organizations.models import Organization
from users.models import PatientProfile

from .models import Transaction
from .permissions import IsOrganizationOwner
from .serializers import BalanceTopUpSerializer, TransactionSerializer
from .swagger_docs import swagger_balance_top_up, swagger_organization_transactions, swagger_patient_transactions


class BalanceTopUpView(APIView):
    @swagger_balance_top_up()
    @transaction.atomic
    def post(self, request):
        serializer = BalanceTopUpSerializer(data=request.data)
        if serializer.is_valid():
            amount = serializer.validated_data['amount']
            try:
                patient_profile = get_object_or_404(PatientProfile, user=request.user)

                transaction_obj = Transaction.objects.create(
                    user=request.user,
                    organization=None,
                    amount=amount,
                    transaction_type=TransactionType.BALANCE_TOP_UP,
                    reason=f'Пополнение баланса на сумму {amount}'
                )

                patient_profile.balance += amount
                patient_profile.save()

                return Response({
                    'message': 'Баланс успешно пополнен',
                    'new_balance': patient_profile.balance,
                    'transaction_id': transaction_obj.id
                }, status=status.HTTP_201_CREATED)
                    
            except Exception as e:
                print(f"Ошибка при пополнении: {e}")
                return Response({
                    'error': 'Ошибка при пополнении баланса'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PatientTransactionsView(ListAPIView):
    serializer_class = TransactionSerializer
    @swagger_patient_transactions()

    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user).order_by('-created_at')


class OrganizationTransactionsView(ListAPIView):
    serializer_class = TransactionSerializer
    permission_classes = [IsOrganizationOwner]
    @swagger_organization_transactions()

    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_queryset(self):
        organization_id = self.kwargs.get('organization_id')
        organization = get_object_or_404(Organization, id=organization_id)

        return Transaction.objects.filter(organization=organization).order_by('created_at')






