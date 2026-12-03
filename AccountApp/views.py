from django.http import HttpResponse, Http404
from django.shortcuts import render, redirect
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import ListView, UpdateView, DeleteView

from .models import Doctor, Patient
from AppointmentApp.models import Appointment
from AppointmentApp.forms import AppointmentUpdateForm


def index(request):
    return render(request, 'AccountApp/index.html', {
        'doctors_count': Doctor.objects.count(),
        'patients_count': Patient.objects.count(),
        'appointments_count': Appointment.objects.count(),
    })


def bonjour(request, classe):
    return HttpResponse(f"Bonjour {classe}")


class ListMedecin(ListView):
    model = Doctor
    template_name = 'AccountApp/list_medecins.html'
    context_object_name = 'doctors'
    ordering = ['username']

    def get_queryset(self):
        return Doctor.objects.prefetch_related('specialties').order_by('username')


def DetailMedecin(request, doctor_id):
    try:
        doctor = Doctor.objects.prefetch_related('specialties', 'appointments__patient').get(pk=doctor_id)
    except Doctor.DoesNotExist:
        raise Http404("Médecin introuvable")
    appointments = doctor.appointments.select_related('patient').order_by('appointment_date')
    return render(request, 'AccountApp/detail_medecin.html', {
        'doctor': doctor,
        'appointments': appointments,
    })


class ListPatient(ListView):
    model = Patient
    template_name = 'AccountApp/list_patients.html'
    context_object_name = 'patients'
    ordering = ['last_name']


def MesRdv(request, patient_id):
    try:
        patient = Patient.objects.get(pk=patient_id)
    except Patient.DoesNotExist:
        raise Http404("Patient introuvable")
    appointments = Appointment.objects.filter(patient=patient).select_related('doctor').order_by('appointment_date')
    return render(request, 'AccountApp/mes_rdv.html', {
        'patient': patient,
        'appointments': appointments,
    })


class UpdateRdv(UpdateView):
    model = Appointment
    form_class = AppointmentUpdateForm
    template_name = 'AccountApp/update_rdv.html'
    queryset = Appointment.objects.filter(status=Appointment.Status.PENDING)

    def get_queryset(self):
        qs = super().get_queryset()
        patient_id = self.kwargs.get('patient_id')
        if patient_id is not None:
            qs = qs.filter(patient_id=patient_id)
        return qs

    def get_success_url(self):
        return reverse('mes_rdv', kwargs={'patient_id': self.object.patient_id})


@require_POST
def cancel_rdv(request, patient_id, rdv_id):
    try:
        rdv = Appointment.objects.get(pk=rdv_id, patient_id=patient_id)
    except Appointment.DoesNotExist:
        raise Http404("Rendez-vous introuvable")
    rdv.status = Appointment.Status.CANCELLED
    rdv.save(update_fields=['status', 'updated_at'])
    return redirect('mes_rdv', patient_id=patient_id)


class DeleteRdv(DeleteView):
    model = Appointment
    template_name = 'AccountApp/delete_rdv.html'
    success_url = reverse_lazy('list_patients')

    def get_queryset(self):
        qs = super().get_queryset()
        patient_id = self.kwargs.get('patient_id')
        if patient_id is not None:
            qs = qs.filter(patient_id=patient_id)
        return qs
