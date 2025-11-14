from rest_framework import generics

from ..models import PatientProfile
from ..serializers import PatientProfileSerializer
from .swagger_docs import (
    swagger_create_patient,
    swagger_delete_patient,
    swagger_get_patient,
    swagger_get_patients_list,
    swagger_partial_update_patient,
    swagger_update_patient,
)


class PatientListCreateView(generics.ListCreateAPIView):
    queryset = PatientProfile.objects.select_related('user')
    serializer_class = PatientProfileSerializer

    @swagger_get_patients_list()
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_create_patient()
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class PatientRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = PatientProfile.objects.select_related('user')
    serializer_class = PatientProfileSerializer

    @swagger_get_patient()
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_update_patient()
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)

    @swagger_partial_update_patient()
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)

    @swagger_delete_patient()
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)