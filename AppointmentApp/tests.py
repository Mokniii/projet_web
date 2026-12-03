from datetime import timedelta
from django.test import TestCase
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.urls import reverse
from django.utils import timezone
from AccountApp.models import Doctor, Patient, Specialty
from .models import Appointment
from .admin import confirm_appointments, cancel_appointments


class AppointmentModelTests(TestCase):
    def setUp(self):
        self.specialty = Specialty.objects.create(name="Cardiologie")
        self.doctor = Doctor.objects.create_user(
            username="dr_unit",
            first_name="Mehdi",
            last_name="Gharbi",
            license_number="654321",
            phone="22223333"
        )
        self.doctor.specialties.add(self.specialty)
        self.patient = Patient.objects.create_user(
            username="pat_unit",
            first_name="Sami",
            last_name="Trabelsi",
            national_id="88887777",
            phone="99998888",
            birth_date=timezone.localdate() - timedelta(days=365 * 25)
        )

    def test_past_appointment_date_clean_validation(self):
        app = Appointment(
            doctor=self.doctor,
            patient=self.patient,
            reason="Contrôle",
            appointment_date=timezone.now() - timedelta(days=1)
        )
        with self.assertRaises(ValidationError):
            app.clean()

    def test_unique_doctor_appointment_date_constraint(self):
        appt_time = timezone.now() + timedelta(days=2)
        Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            reason="Première consultation",
            appointment_date=appt_time
        )
        with self.assertRaises(IntegrityError):
            Appointment.objects.create(
                doctor=self.doctor,
                patient=self.patient,
                reason="Deuxième consultation conflit",
                appointment_date=appt_time
            )

    def test_admin_actions_confirm_cancel(self):
        appt1 = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            reason="Test action 1",
            status=Appointment.Status.PENDING,
            appointment_date=timezone.now() + timedelta(days=3)
        )
        appt2 = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            reason="Test action 2",
            status=Appointment.Status.PENDING,
            appointment_date=timezone.now() + timedelta(days=4)
        )

        qs = Appointment.objects.filter(pk__in=[appt1.pk, appt2.pk])
        confirm_appointments(None, None, qs)
        appt1.refresh_from_db()
        appt2.refresh_from_db()
        self.assertEqual(appt1.status, Appointment.Status.CONFIRMED)
        self.assertEqual(appt2.status, Appointment.Status.CONFIRMED)

        cancel_appointments(None, None, qs)
        appt1.refresh_from_db()
        appt2.refresh_from_db()
        self.assertEqual(appt1.status, Appointment.Status.CANCELLED)
        self.assertEqual(appt2.status, Appointment.Status.CANCELLED)


class AppointmentViewTests(TestCase):
    def setUp(self):
        self.specialty = Specialty.objects.create(name="Neurologie")
        self.doctor = Doctor.objects.create_user(
            username="dr_view",
            first_name="Karim",
            last_name="Mansour",
            license_number="777888",
            phone="22444555"
        )
        self.doctor.specialties.add(self.specialty)
        self.patient = Patient.objects.create_user(
            username="pat_view",
            first_name="Ines",
            last_name="Mejri",
            national_id="77776666",
            phone="99777666",
            birth_date=timezone.localdate() - timedelta(days=365 * 24)
        )
        self.other_patient = Patient.objects.create_user(
            username="pat_other",
            first_name="Khaled",
            last_name="Ayari",
            national_id="55554444",
            phone="99555444",
            birth_date=timezone.localdate() - timedelta(days=365 * 30)
        )
        self.rdv_pending = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            reason="Migraine",
            status=Appointment.Status.PENDING,
            appointment_date=timezone.now() + timedelta(days=2)
        )
        self.rdv_confirmed = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            reason="Suivi",
            status=Appointment.Status.CONFIRMED,
            appointment_date=timezone.now() + timedelta(days=3)
        )

    def test_re_path_status_routes(self):
        # Valid routes
        self.assertEqual(self.client.get('/rdv/rendez-vous/confirme/').status_code, 200)
        self.assertEqual(self.client.get('/rdv/rendez-vous/en-attente/').status_code, 200)
        self.assertEqual(self.client.get('/rdv/rendez-vous/annule/').status_code, 200)

        # Invalid regex routes from case study table
        self.assertEqual(self.client.get('/rdv/rendez-vous/inconnu/').status_code, 404)
        self.assertEqual(self.client.get('/rdv/rendez-vous/confirme/extra/').status_code, 404)
        self.assertEqual(self.client.get('/rdv/rendez-vous/Confirme/').status_code, 404)
        self.assertEqual(self.client.get('/rdv/rendez-vous/confirmetruc/').status_code, 404)

    def test_detail_rdv_patient_ownership(self):
        resp = self.client.get(reverse('detail_rdv', args=[self.patient.id, self.rdv_pending.id]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Aucune ordonnance")

        # Belongs to another patient -> 404
        wrong_patient_resp = self.client.get(
            reverse('detail_rdv', args=[self.other_patient.id, self.rdv_pending.id])
        )
        self.assertEqual(wrong_patient_resp.status_code, 404)

        # Non-existent -> 404
        missing_resp = self.client.get(reverse('detail_rdv', args=[self.patient.id, 99999]))
        self.assertEqual(missing_resp.status_code, 404)

    def test_generic_appointment_list_and_detail(self):
        list_resp = self.client.get(reverse('appointment_list'))
        self.assertEqual(list_resp.status_code, 200)
        self.assertContains(list_resp, "Mansour")

        detail_resp = self.client.get(reverse('appointment_detail', args=[self.rdv_confirmed.id]))
        self.assertEqual(detail_resp.status_code, 200)
        self.assertContains(detail_resp, "Suivi")

    def test_prendre_rdv_create_view(self):
        future_dt = (timezone.now() + timedelta(days=12)).strftime('%Y-%m-%dT%H:%M')
        resp = self.client.post(
            reverse('prendre_rdv', args=[self.patient.id]),
            data={
                'doctor': self.doctor.id,
                'appointment_date': future_dt,
                'reason': 'Nouveau rendez-vous test'
            }
        )
        self.assertRedirects(resp, reverse('mes_rdv', args=[self.patient.id]))
        created = Appointment.objects.get(reason='Nouveau rendez-vous test')
        self.assertEqual(created.patient, self.patient)
        self.assertEqual(created.status, Appointment.Status.PENDING)
