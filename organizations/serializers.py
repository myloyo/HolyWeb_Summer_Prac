from rest_framework import serializers

from users.models import DoctorProfile
from users.serializers import DoctorProfileSerializer

from .models import DoctorService, Organization, Room, Service


class OrganizationSerializer(serializers.ModelSerializer):
    owner_user = serializers.StringRelatedField()
    owner_user_id = serializers.IntegerField(write_only=True, required=False)

    class Meta:
        model = Organization
        fields = ['id', 'name', 'address', 'inn', 'balance', 'owner_user', 'owner_user_id']

    def create(self, validated_data):
        validated_data['owner_user'] = self.context['request'].user
        return super().create(validated_data)

class RoomSerializer(serializers.ModelSerializer):
    organization = serializers.StringRelatedField(read_only=True)
    organization_id = serializers.PrimaryKeyRelatedField(queryset=Organization.objects.all(), source='organization', write_only=True, required=True)

    class Meta:
        model = Room
        fields = ['id', 'name', 'organization', 'organization_id']


class ServiceSerializer(serializers.ModelSerializer):
    room = RoomSerializer(read_only=True)
    room_id = serializers.PrimaryKeyRelatedField(queryset=Room.objects.all(), source='room', write_only=True)

    doctors = serializers.SerializerMethodField()

    class Meta:
        model = Service
        fields = ['id', 'name', 'duration', 'price', 'room', 'room_id', 'doctors']

    def get_doctors(self, obj):
        doctor_services = obj.doctors.select_related('doctor')
        return [DoctorProfileSerializer(ds.doctor).data for ds in doctor_services]

    def validate_room_id(self, value):
        user = self.context['request'].user
        if user.is_superuser:
            return value

        if user.is_authenticated and hasattr(user, 'owned_organizations'):
            user_orgs = user.owned_organizations.all()
            if value.organization not in user_orgs:
                raise serializers.ValidationError("Эта комната не принадлежит вашей организации")
        return value

class DoctorServiceSerializer(serializers.ModelSerializer):
    doctor = DoctorProfileSerializer(read_only=True)
    doctor_id = serializers.PrimaryKeyRelatedField(queryset=DoctorProfile.objects.all(), source='doctor', write_only=True)
    service = ServiceSerializer(read_only=True)
    service_id = serializers.PrimaryKeyRelatedField(queryset=Service.objects.all(), source='service', write_only=True)

    class Meta:
        model = DoctorService
        fields = ['id', 'doctor', 'doctor_id', 'service', 'service_id']


class DoctorServiceListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ['id', 'name', 'duration', 'price']


class DoctorServiceCreateSerializer(serializers.ModelSerializer):
    doctor_id = serializers.PrimaryKeyRelatedField(
        queryset=DoctorProfile.objects.all(),
        source='doctor'
    )
    service_id = serializers.PrimaryKeyRelatedField(
        queryset=Service.objects.all(),
        source='service'
    )

    class Meta:
        model = DoctorService
        fields = ['doctor_id', 'service_id']

    def validate(self, data):
        doctor = data['doctor']
        service = data['service']
        doctor_org = doctor.organization
        service_org = service.room.organization

        if DoctorService.objects.filter(doctor=doctor, service=service).exists():
            raise serializers.ValidationError("Эта услуга уже привязана к данному врачу")

        if service_org != doctor_org:
            new_room, created = Room.objects.get_or_create(
                name=service.room.name,
                organization=doctor_org,
                defaults={
                    'name': service.room.name,
                    'organization': doctor_org
                }
            )

            new_service = Service.objects.create(
                name=service.name,
                duration=service.duration,
                price=service.price,
                room=new_room
            )

            data['service'] = new_service

        return data
