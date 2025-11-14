from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema

from ...serializers import DayOffShiftSerializer, DoctorProfileSerializer, EndShiftSerializer, StartShiftSerializer


def swagger_get_doctors_with_filter():
    return swagger_auto_schema(
        operation_description="Получение списка докторов с возможностью фильтрации по ID услуги",
        manual_parameters=[
            openapi.Parameter(
                name='services__service',
                in_=openapi.IN_QUERY,
                description='ID услуги для фильтрации докторов',
                type=openapi.TYPE_INTEGER,
            )
        ],
        responses={200: DoctorProfileSerializer(many=True)}
    )

def swagger_post_doctor():
    return swagger_auto_schema(
        operation_description="Создание нового доктора",
        request_body=DoctorProfileSerializer,
        responses={201: DoctorProfileSerializer()}
    )

def swagger_get_doctor():
    return swagger_auto_schema(
        operation_description="Получение данных конкретного доктора",
        responses={200: DoctorProfileSerializer()}
    )

def swagger_update_doctor():
    return swagger_auto_schema(
        operation_description="Обновление данных доктора",
        request_body=DoctorProfileSerializer,
        responses={200: DoctorProfileSerializer()}
    )

def swagger_partial_update_doctor():
    return swagger_auto_schema(
        operation_description="Частичное обновление данных доктора",
        request_body=DoctorProfileSerializer,
        responses={200: DoctorProfileSerializer()}
    )

def swagger_delete_doctor():
    return swagger_auto_schema(
        operation_description="Удаление доктора",
        responses={204: 'Доктор удалён'}
    )

def swagger_start_shift():
    return swagger_auto_schema(
        operation_description="Открытие смены для доктора. Устанавливает статус `at_work` и текущее время начала смены.",
        request_body=StartShiftSerializer,
        responses={200: StartShiftSerializer()},
    )


def swagger_end_shift():
    return swagger_auto_schema(
        operation_description="Закрытие смены для доктора. Устанавливает статус `ended` и фиксирует текущее время завершения.",
        responses={200: EndShiftSerializer()},
    )


def swagger_day_off_shift():
    return swagger_auto_schema(
        operation_description="Отметить день как выходной для доктора. Устанавливает статус `day_off` на указанную дату.",
        request_body=DayOffShiftSerializer,
        responses={200: DayOffShiftSerializer()},
    )
