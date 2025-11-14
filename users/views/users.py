from rest_framework import generics, status
from rest_framework.parsers import JSONParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from ..serializers import ChangePasswordSerializer, SimpleLoginSerializer, UserProfileSerializer
from .swagger_docs import swagger_change_password, swagger_get_user, swagger_simple_login


class UserProfileView(generics.RetrieveAPIView):
    serializer_class = UserProfileSerializer
    @swagger_get_user()
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_object(self):
        return self.request.user

class ChangePasswordView(generics.CreateAPIView):
    @swagger_change_password()
    def post(self, request):
        user = request.user
        serializer = ChangePasswordSerializer(data=request.data)

        if serializer.is_valid():
            if not user.check_password(serializer.data.get('old_password')):
                return Response({"error": "Неверный текущий пароль"}, status=400)

            user.set_password(serializer.data.get('new_password'))
            user.save()
            return Response({"message": "Пароль успешно изменен"}, status=200)

        return Response(serializer.errors, status=400)


class SimpleLoginView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    parser_classes = [JSONParser]

    @swagger_simple_login()
    def post(self, request):
        serializer = SimpleLoginSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.save()
            return Response(data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)