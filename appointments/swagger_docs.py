from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema

from .serializers import (
    AppointmentEndSerializer,
    AppointmentNoShowSerializer,
    AppointmentSerializer,
    AppointmentStartSerializer,
    CancelAppointmentSerializer,
    CreateAppointmentSerializer,
)


def swagger_create_appointment():
    return swagger_auto_schema(
        operation_description="Создание записи на прием",
        request_body=CreateAppointmentSerializer,
        responses={
            201: openapi.Response(
                description="Запись на прием создана успешно",
                examples={
                    "application/json": {
                        "message": "Запись на прием создана успешно",
                        "appointment_id": 1,
                        "remaining_balance": 500.00
                    }
                }
            ),
            400: "Ошибка валидации или недостаточно средств"
        }
    )


def swagger_patient_appointments():
    return swagger_auto_schema(
        operation_description="Получение списка записей текущего пользователя",
        responses={200: AppointmentSerializer(many=True)}
    )


def swagger_doctor_appointments():
    return swagger_auto_schema(
        operation_description="Получение списка записей врача (только для врачей)",
        responses={200: AppointmentSerializer(many=True)}
    )


def swagger_appointment_detail():
    return swagger_auto_schema(
        operation_description="Получение деталей записи на прием",
        manual_parameters=[
            openapi.Parameter(
                'id',
                openapi.IN_PATH,
                description="ID записи на прием",
                type=openapi.TYPE_INTEGER,
                required=True
            )
        ],
        responses={
            200: AppointmentSerializer,
            404: "Запись не найдена"
        }
    )


def swagger_cancel_appointment():
    return swagger_auto_schema(
        operation_description="Отмена записи на прием пациентом",
        request_body=CancelAppointmentSerializer,
        manual_parameters=[
            openapi.Parameter(
                'appointment_id',
                openapi.IN_PATH,
                description="ID записи на прием",
                type=openapi.TYPE_INTEGER,
                required=True
            )
        ],
        responses={
            200: openapi.Response(
                description="Запись отменена успешно",
                examples={
                    "application/json": {
                        "message": "Запись отменена успешно",
                        "refund_amount": 500.00,
                        "new_balance": 1000.00
                    }
                }
            ),
            400: "Ошибка валидации или запись нельзя отменить",
            404: "Запись не найдена"
        }
    )

def swagger_start_appointment():
    return swagger_auto_schema(
        operation_description="Подтверждение начала приёма",
        request_body=AppointmentStartSerializer,
        responses={200: AppointmentStartSerializer()}
    )


def swagger_end_appointment():
    return swagger_auto_schema(
        operation_description="Завершение приёма с указанием протокола",
        request_body=AppointmentEndSerializer,
        responses={200: AppointmentEndSerializer()}
    )


def swagger_no_show_appointment():
    return swagger_auto_schema(
        operation_description="Отметка о неявке пациента на приём",
        request_body=AppointmentNoShowSerializer,
        responses={200: AppointmentNoShowSerializer()}
    )

def swagger_manual_refund_appointment():
    return swagger_auto_schema(
        operation_description="Отмена конкретной записи организацией/врачом",
        request_body=CancelAppointmentSerializer,
        manual_parameters=[
            openapi.Parameter(
                'appointment_id',
                openapi.IN_PATH,
                description="ID записи на прием",
                type=openapi.TYPE_INTEGER,
                required=True
            )
        ],
        responses={
            200: openapi.Response(
                description="Запись отменена успешно",
                examples={
                    "application/json": {
                        "message": "Запись отменена, средства возвращены",
                        "refund_amount": 500.00,
                        "new_balance": 0.00
                    }
                }
            ),
            400: "Ошибка валидации или запись нельзя отменить",
            404: "Запись не найдена"
        }
    )
