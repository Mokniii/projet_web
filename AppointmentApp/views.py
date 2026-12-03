from django.http import Http404
from django.shortcuts import render
from django.urls import reverse
from django.views.generic import ListView, DetailView, CreateView

from AccountApp.models import Patient
from .models import Appointment
from .forms import AppointmentForm

STATUS_SLUG_MAP = {
    'en-attente': Appointment.Status.PENDING,
    'confirme': Appointment.Status.CONFIRMED,
    'annule': Appointment.Status.CANCELLED,
}


def rdv_by_status(request, status):
    mapped_status = STATUS_SLUG_MAP.get(status)
    if mapped_status is None:
        raise Http404("Statut invalide")
    appointments = Appointment.objects.filter(status=mapped_status).select_related('doctor', 'patient').order_by('appointment_date')
    status_label = dict(Appointment.Status.choices).get(mapped_status, status)
    return render(request, 'AppointmentApp/rdv_by_status.html', {
        'appointments': appointments,
        'status_slug': status,
        'status_label': status_label,
    })


def DetailRdv(request, patient_id, rdv_id):
    try:
        rdv = Appointment.objects.select_related('doctor', 'patient').get(pk=rdv_id, patient_id=patient_id)
    except Appointment.DoesNotExist:
        raise Http404("Rendez-vous introuvable")
    return render(request, 'AppointmentApp/detail_rdv.html', {
        'rdv': rdv,
    })


class AppointmentListView(ListView):
    model = Appointment
    template_name = 'AppointmentApp/appointment_list.html'
    context_object_name = 'appointments'
    ordering = ['-appointment_date']

    def get_queryset(self):
        return Appointment.objects.select_related('doctor', 'patient').order_by('-appointment_date')


class AppointmentDetailView(DetailView):
    model = Appointment
    template_name = 'AppointmentApp/appointment_detail.html'
    context_object_name = 'rdv'

    def get_queryset(self):
        return Appointment.objects.select_related('doctor', 'patient')


class PrendreRdv(CreateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = 'AppointmentApp/prendre_rdv.html'

    def dispatch(self, request, *args, **kwargs):
        try:
            self.patient = Patient.objects.get(pk=self.kwargs['patient_id'])
        except Patient.DoesNotExist:
            raise Http404("Patient introuvable")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patient'] = self.patient
        return context

    def form_valid(self, form):
        form.instance.patient = self.patient
        form.instance.status = Appointment.Status.PENDING
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('mes_rdv', kwargs={'patient_id': self.patient.pk})
