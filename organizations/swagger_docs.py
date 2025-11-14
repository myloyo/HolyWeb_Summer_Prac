from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema

from .serializers import (
    DoctorServiceCreateSerializer,
    ServiceSerializer,
)


def swagger_get_service_list():
    return swagger_auto_schema(
        operation_description="Получить список услуг",
        manual_parameters=[
            openapi.Parameter(
                'doctors',
                openapi.IN_QUERY,
                description="Фильтр по ID врача",
                type=openapi.TYPE_INTEGER
            )
        ],
        responses={
            200: ServiceSerializer(many=True),
            400: "Неверные параметры запроса"
        }
    )

def swagger_post_service():
    return swagger_auto_schema(
        operation_description="Создать новую услугу",
        request_body=ServiceSerializer,
        responses={
            201: ServiceSerializer(),
            400: "Неверные данные"
        }
    )


def swagger_post_doctor_service():
    return swagger_auto_schema(
        operation_description="Добавить услугу врачу",
        request_body=DoctorServiceCreateSerializer,
        responses={
            201: "Услуга успешно добавлена врачу",
            400: "Ошибка валидации",
            403: "Доступ запрещен"
        }
    )


def swagger_copy_service():
    return swagger_auto_schema(
        operation_description="Скопировать услугу в другую организацию",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'service_id': openapi.Schema(type=openapi.TYPE_INTEGER),
                'organization_id': openapi.Schema(type=openapi.TYPE_INTEGER),
            }
        ),
        responses={
            201: ServiceSerializer(),
            400: "Ошибка валидации"
        }
    )