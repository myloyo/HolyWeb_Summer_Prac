from django.urls import path

from . import views

urlpatterns = [
    path('balance/', views.BalanceTopUpView.as_view(), name='balance-top-up'),
    path('my/', views.PatientTransactionsView.as_view(), name='patient-transactions'),
    path('organization/<int:organization_id>/', views.OrganizationTransactionsView.as_view(), name='organization-transactions'),
]
