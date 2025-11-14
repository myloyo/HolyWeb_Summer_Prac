from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema

from ...serializers import ChangePasswordSerializer, SimpleLoginSerializer, UserProfileSerializer


def swagger_get_user():
    return swagger_auto_schema(
            operation_description="Получение информации о текущем пользователе",
            responses={200: UserProfileSerializer()}
        )

def swagger_change_password():
    return swagger_auto_schema(
        operation_description="Смена пароля пользователя",
        request_body=ChangePasswordSerializer,
        responses={
            200: openapi.Response(
                description="Пароль успешно изменен",
                examples={
                    "application/json": {
                        "message": "Пароль успешно изменен"
                    }
                }
            ),
            400: openapi.Response(
                description="Ошибка при смене пароля",
                examples={
                    "application/json": {
                        "error": "Неверный текущий пароль"
                    }
                }
            )
        }
    )

def swagger_simple_login():
    return swagger_auto_schema(
        operation_description="Упрощенная авторизация по email (для телеграм бота)",
        request_body=SimpleLoginSerializer,
        responses={
            200: "Успешная авторизация, возвращает JWT токен",
            400: "Неверные данные"
        }
    )