from datetime import date

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics
from rest_framework.generics import GenericAPIView

from ..models import DoctorProfile, DoctorShift
from ..serializers import DayOffShiftSerializer, DoctorProfileSerializer, EndShiftSerializer, StartShiftSerializer
from .swagger_docs import (
    swagger_day_off_shift,
    swagger_delete_doctor,
    swagger_end_shift,
    swagger_get_doctor,
    swagger_get_doctors_with_filter,
    swagger_partial_update_doctor,
    swagger_post_doctor,
    swagger_start_shift,
    swagger_update_doctor,
)


class DoctorListCreateView(generics.ListCreateAPIView):
    queryset = DoctorProfile.objects.select_related('user', 'organization')
    serializer_class = DoctorProfileSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['services__service']

    @swagger_get_doctors_with_filter()
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_post_doctor()
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class DoctorRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = DoctorProfile.objects.select_related('user', 'organization')
    serializer_class = DoctorProfileSerializer

    @swagger_get_doctor()
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_update_doctor()
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)

    @swagger_partial_update_doctor()
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)

    @swagger_delete_doctor()
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)


class StartShiftView(generics.CreateAPIView):
    serializer_class = StartShiftSerializer

    def perform_create(self, serializer):
        doctor_id = self.kwargs['doctor_id']
        serializer.save(doctor_id=doctor_id)

    @swagger_start_shift()
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class EndShiftView(generics.mixins.UpdateModelMixin,
                    GenericAPIView):
    queryset = DoctorShift.objects.all()
    serializer_class = EndShiftSerializer

    def get_object(self):
        doctor_id = self.kwargs['doctor_id']
        return DoctorShift.objects.get(doctor_id=doctor_id, date=date.today())

    @swagger_end_shift()
    def put(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)


class DayOffShiftView(generics.CreateAPIView):
    queryset = DoctorShift.objects.all()
    serializer_class = DayOffShiftSerializer

    @swagger_day_off_shift()
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)
