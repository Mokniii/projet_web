from datetime import timedelta
from django.test import TestCase
from django.core.exceptions import ValidationError
from django.db import IntegrityError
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
        # Impossible de créer un rendez-vous dans le passé via clean()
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
        # Créer un 2ème RDV pour le même médecin au même moment doit lever IntegrityError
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
