from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema

from .serializers import BalanceTopUpSerializer, TransactionSerializer


def swagger_balance_top_up():
    return swagger_auto_schema(
            operation_description="Пополнение баланса пациента",
            request_body=BalanceTopUpSerializer,
            responses={
                201: openapi.Response(
                    description="Баланс успешно пополнен",
                    examples={
                        "application/json": {
                            "message": "Баланс успешно пополнен",
                            "new_balance": 1500.00,
                            "transaction_id": 1
                        }
                    }
                ),
                400: "Ошибка валидации или недостаточно средств"
            }
        )

def swagger_patient_transactions():
    return swagger_auto_schema(
        operation_description="Получение списка транзакций текущего пользователя",
        responses={
            200: TransactionSerializer(many=True)
        }
    )

def swagger_organization_transactions():
    return swagger_auto_schema(
        operation_description="Получение списка транзакций организации (только для владельца)",
        manual_parameters=[
            openapi.Parameter(
                'organization_id',
                openapi.IN_PATH,
                description="ID организации",
                type=openapi.TYPE_INTEGER,
                required=True
            )
        ],
        responses={
            200: TransactionSerializer(many=True),
            404: "Организация не найдена"
        }
    )