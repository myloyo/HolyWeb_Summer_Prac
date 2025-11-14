from drf_yasg.utils import swagger_auto_schema

from ...serializers import PatientProfileSerializer


def swagger_get_patients_list():
    return swagger_auto_schema(
        operation_description="Получение списка пациентов",
        responses={200: PatientProfileSerializer(many=True)}
    )

def swagger_create_patient():
    return swagger_auto_schema(
        operation_description="Создание нового пациента",
        request_body=PatientProfileSerializer,
        responses={201: PatientProfileSerializer()}
    )

def swagger_get_patient():
    return swagger_auto_schema(
        operation_description="Получение данных конкретного пациента",
        responses={200: PatientProfileSerializer()}
    )

def swagger_update_patient():
    return swagger_auto_schema(
        operation_description="Обновление данных пациента",
        request_body=PatientProfileSerializer,
        responses={200: PatientProfileSerializer()}
    )

def swagger_partial_update_patient():
    return swagger_auto_schema(
        operation_description="Частичное обновление данных пациента",
        request_body=PatientProfileSerializer,
        responses={200: PatientProfileSerializer()}
    )

def swagger_delete_patient():
    return swagger_auto_schema(
        operation_description="Удаление пациента",
        responses={204: 'Пациент удалён'}
    )