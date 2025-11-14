from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response

from users.models import DoctorProfile

from .models import DoctorService, Organization, Room, Service
from .serializers import (
    DoctorServiceCreateSerializer,
    DoctorServiceSerializer,
    OrganizationSerializer,
    RoomSerializer,
    ServiceSerializer,
)
from .swagger_docs import (
    swagger_copy_service,
    swagger_get_service_list,
    swagger_post_doctor_service,
    swagger_post_service,
)


class ServiceListCreateView(generics.ListCreateAPIView):
    queryset = Service.objects.all()
    serializer_class = ServiceSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = {'doctors': ['exact']}

    @swagger_get_service_list()
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


    @swagger_post_service()
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class OrganizationListCreateView(generics.ListCreateAPIView):
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer

class OrganizationRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer


class RoomListCreateView(generics.ListCreateAPIView):
    queryset = Room.objects.all()
    serializer_class = RoomSerializer

    def perform_create(self, serializer):
        if hasattr(self.request.user, 'owned_organizations'):
            org = self.request.user.owned_organizations.first()
            if org:
                serializer.save(organization=org)
            else:
                raise ValidationError("У вас нет организации")
        else:
            raise ValidationError("Только владелец организации может создавать комнаты")


class RoomRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Room.objects.all()
    serializer_class = RoomSerializer


class DoctorServiceCreateView(generics.ListCreateAPIView):
    serializer_class = DoctorServiceCreateSerializer
    @swagger_post_doctor_service()

    def get_queryset(self):
        doctor_id = self.kwargs['doctor_id']
        doctor = get_object_or_404(DoctorProfile, id=doctor_id)
        return DoctorService.objects.filter(doctor=doctor)

    def post(self, request, *args, **kwargs):
        data = request.data.copy()
        data['doctor_id'] = self.kwargs['doctor_id']
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)

        if not request.user.is_superuser:
            return Response(
                {"error": "Только администратор может выполнять это действие"},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer.save()

        return Response(
            {"message": "Услуга успешно добавлена врачу"},
            status=status.HTTP_201_CREATED
        )

class DoctorServiceListView(generics.ListAPIView):
    serializer_class = DoctorServiceSerializer
    queryset = DoctorService.objects.all()
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['doctor', 'service']


class CopyServiceView(generics.CreateAPIView):
    @swagger_copy_service()
    def post(self, request):
        service_id = request.data.get('service_id')
        organization_id = request.data.get('organization_id')

        try:
            service = Service.objects.get(id=service_id)
            organization = Organization.objects.get(id=organization_id)

            if organization.owner_user != request.user and not request.user.is_superuser:
                return Response(
                    {"error": "Вы не владелец целевой организации"},
                    status=status.HTTP_403_FORBIDDEN
                )

            new_room, created = Room.objects.get_or_create(
                name=service.room.name,
                organization=organization,
                defaults={'name': service.room.name}
            )

            new_service = Service.objects.create(
                name=service.name,
                duration=service.duration,
                price=service.price,
                room=new_room
            )

            return Response(
                ServiceSerializer(new_service).data,
                status=status.HTTP_201_CREATED
            )

        except (Service.DoesNotExist, Organization.DoesNotExist):
            return Response(
                {"error": "Услуга или организация не найдены"},
                status=status.HTTP_404_NOT_FOUND
            )