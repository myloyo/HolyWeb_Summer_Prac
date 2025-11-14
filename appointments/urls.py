from django.urls import path

from . import views

urlpatterns = [
    path('', views.CreateAppointmentView.as_view(), name='create-appointment'),
    path('my/', views.PatientAppointmentsView.as_view(), name='patient-appointments'),
    path('doctor/', views.DoctorAppointmentsView.as_view(), name='doctor-appointments'),
    path('<int:id>/', views.AppointmentDetailView.as_view(), name='appointment-detail'),
    path('<int:appointment_id>/cancel/', views.CancelAppointmentView.as_view(), name='cancel-appointment'),
    path('<int:pk>/start/', views.StartAppointmentView.as_view(), name='start_appointment'),
    path('<int:pk>/end/', views.EndAppointmentView.as_view(), name='end_appointment'),
    path('<int:pk>/no-show/', views.NoShowAppointmentView.as_view(), name='no_show_appointment'),
    path('<int:appointment_id>/cancel-by-organization', views.OrganizationCancelAppointmentView.as_view(), name='cancel-by-organization')
]
