from django.urls import path

from . import views

urlpatterns = [
    path('patients/', views.PatientListCreateView.as_view(), name='patient_list_create'),
    path('patients/<int:pk>/', views.PatientRetrieveUpdateDestroyView.as_view(), name='patient_detail'),
    path('me/', views.UserProfileView.as_view(), name='user_profile'),
    path('doctors/', views.DoctorListCreateView.as_view(), name='doctor_list_create'),
    path('doctors/<int:pk>/', views.DoctorRetrieveUpdateDestroyView.as_view(), name='doctor_detail'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change-password'),
    path('doctors/<int:doctor_id>/shift/start/', views.StartShiftView.as_view(), name='start-shift'),
    path('doctors/<int:doctor_id>/shift/end/', views.EndShiftView.as_view(), name='end-shift'),
    path('doctors/<int:doctor_id>/shift/day-off/', views.DayOffShiftView.as_view(), name='dayoff-shift'),
    path('simple-auth/', views.SimpleLoginView.as_view(), name='simple-auth'),
]
