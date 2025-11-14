from django.urls import path

from . import views

urlpatterns = [
    path('', views.OrganizationListCreateView.as_view(), name='organization_list_create'),
    path('<int:pk>/', views.OrganizationRetrieveUpdateDestroyView.as_view(), name='organization_detail'),
    path('rooms/', views.RoomListCreateView.as_view(), name='room_list_create'),
    path('rooms/<int:pk>/', views.RoomRetrieveUpdateDestroyView.as_view(), name='room_detail'),
    path('services/', views.ServiceListCreateView.as_view(), name='service_list_create'),
    path('doctors/<int:doctor_id>/services/', views.DoctorServiceCreateView.as_view(), name='doctor-services'),
    path('doctor-services/', views.DoctorServiceListView.as_view(), name='doctor-service-list'),
    path('<int:pk>/services/copy', views.CopyServiceView.as_view(), name='copy-service'),
]