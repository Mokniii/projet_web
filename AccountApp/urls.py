from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('bonjour/<str:classe>/', views.bonjour, name='bonjour'),
    path('medecins/', views.ListMedecin.as_view(), name='list_medecins'),
    path('medecins/<int:doctor_id>/', views.DetailMedecin, name='detail_medecin'),
    path('patients/', views.ListPatient.as_view(), name='list_patients'),
    path('patients/<int:patient_id>/rdv/', views.MesRdv, name='mes_rdv'),
    path('patients/<int:patient_id>/rdv/<int:pk>/modifier/', views.UpdateRdv.as_view(), name='update_rdv'),
    path('patients/<int:patient_id>/rdv/<int:rdv_id>/annuler/', views.cancel_rdv, name='cancel_rdv'),
    path('patients/<int:patient_id>/rdv/<int:pk>/supprimer/', views.DeleteRdv.as_view(), name='delete_rdv'),
]
