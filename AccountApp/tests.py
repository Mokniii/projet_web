from datetime import timedelta
from django.test import TestCase
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from .models import Specialty, Doctor, Patient
from AppointmentApp.models import Appointment

User = get_user_model()


class AccountAppModelTests(TestCase):
    def setUp(self):
        self.specialty = Specialty.objects.create(name="Cardiologie")

    def test_specialty_str(self):
        self.assertEqual(str(self.specialty), "Cardiologie")

    def test_doctor_creation_and_inheritance(self):
        doc = Doctor.objects.create_user(
            username="dr_test",
            first_name="Jean",
            last_name="Dupont",
            email="dupont@test.tn",
            password="testpassword",
            license_number="123456",
            phone="12345678"
        )
        doc.specialties.add(self.specialty)
        self.assertEqual(str(doc), "Dr. Dupont Jean")
        self.assertEqual(doc.specialties.count(), 1)
        self.assertTrue(doc.has_usable_password())

    def test_patient_birth_date_validation(self):
        patient = Patient(
            username="patient_futur",
            first_name="Ali",
            last_name="Ben Salah",
            national_id="12345678",
            phone="87654321",
            birth_date=timezone.localdate() + timedelta(days=1)
        )
        with self.assertRaises(ValidationError):
            patient.full_clean()

    def test_secretaires_group_permissions(self):
        secretaire = User.objects.create_user(
            username="sec_test",
            password="secpassword",
            is_staff=True
        )
        group, _ = Group.objects.get_or_create(name="Secrétaires")
        secretaire.groups.add(group)
        self.assertTrue(secretaire.is_staff)
        self.assertFalse(secretaire.is_superuser)


class AccountAppViewTests(TestCase):
    def setUp(self):
        self.specialty = Specialty.objects.create(name="Dermatologie")
        self.doctor1 = Doctor.objects.create_user(
            username="b_doctor",
            first_name="Salma",
            last_name="Trabelsi",
            license_number="111111",
            phone="22111222"
        )
        self.doctor2 = Doctor.objects.create_user(
            username="a_doctor",
            first_name="Ahmed",
            last_name="Gharbi",
            license_number="222222",
            phone="22333444"
        )
        self.doctor1.specialties.add(self.specialty)
        self.patient = Patient.objects.create_user(
            username="patient_emna",
            first_name="Emna",
            last_name="Ben Ali",
            national_id="12345678",
            phone="98765432",
            birth_date=timezone.localdate() - timedelta(days=365 * 22)
        )
        self.pending_rdv = Appointment.objects.create(
            doctor=self.doctor1,
            patient=self.patient,
            reason="Consultation initiale",
            status=Appointment.Status.PENDING,
            appointment_date=timezone.now() + timedelta(days=5)
        )
        self.confirmed_rdv = Appointment.objects.create(
            doctor=self.doctor2,
            patient=self.patient,
            reason="Suivi confirmé",
            status=Appointment.Status.CONFIRMED,
            appointment_date=timezone.now() + timedelta(days=7)
        )

    def test_bonjour_view(self):
        response = self.client.get(reverse('bonjour', args=['3A27']))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.decode(), "Bonjour 3A27")

    def test_list_medecin_ordered_by_username(self):
        response = self.client.get(reverse('list_medecins'))
        self.assertEqual(response.status_code, 200)
        doctors = list(response.context['doctors'])
        self.assertEqual([d.username for d in doctors], ['a_doctor', 'b_doctor'])
        self.assertContains(response, "Dermatologie")

    def test_detail_medecin_and_404(self):
        response = self.client.get(reverse('detail_medecin', args=[self.doctor1.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Trabelsi")
        self.assertContains(response, "Dermatologie")

        not_found = self.client.get(reverse('detail_medecin', args=[99999]))
        self.assertEqual(not_found.status_code, 404)

    def test_list_patient_and_mes_rdv(self):
        response = self.client.get(reverse('list_patients'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse('mes_rdv', args=[self.patient.id]))

        rdv_resp = self.client.get(reverse('mes_rdv', args=[self.patient.id]))
        self.assertEqual(rdv_resp.status_code, 200)
        self.assertContains(rdv_resp, "Rendez-vous de patient_emna")
        self.assertContains(rdv_resp, "En attente")
        self.assertContains(rdv_resp, "Confirmé")

        not_found = self.client.get(reverse('mes_rdv', args=[99999]))
        self.assertEqual(not_found.status_code, 404)

    def test_update_rdv_only_pending(self):
        # PENDING appointment can be updated
        new_date = (timezone.now() + timedelta(days=10)).strftime('%Y-%m-%dT%H:%M')
        resp = self.client.post(
            reverse('update_rdv', args=[self.patient.id, self.pending_rdv.id]),
            data={'appointment_date': new_date, 'reason': 'Motif modifié'}
        )
        self.assertRedirects(resp, reverse('mes_rdv', args=[self.patient.id]))
        self.pending_rdv.refresh_from_db()
        self.assertEqual(self.pending_rdv.reason, 'Motif modifié')

        # CONFIRMED appointment cannot be updated (returns 404 due to queryset filter)
        resp_confirmed = self.client.get(
            reverse('update_rdv', args=[self.patient.id, self.confirmed_rdv.id])
        )
        self.assertEqual(resp_confirmed.status_code, 404)

    def test_cancel_rdv_post(self):
        resp = self.client.post(
            reverse('cancel_rdv', args=[self.patient.id, self.pending_rdv.id])
        )
        self.assertRedirects(resp, reverse('mes_rdv', args=[self.patient.id]))
        self.pending_rdv.refresh_from_db()
        self.assertEqual(self.pending_rdv.status, Appointment.Status.CANCELLED)

        # Disabled button in MesRdv after cancellation
        mes_rdv_resp = self.client.get(reverse('mes_rdv', args=[self.patient.id]))
        self.assertContains(mes_rdv_resp, "disabled")

    def test_delete_rdv(self):
        get_resp = self.client.get(
            reverse('delete_rdv', args=[self.patient.id, self.pending_rdv.id])
        )
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, "Voulez-vous vraiment supprimer le rendez-vous")

        post_resp = self.client.post(
            reverse('delete_rdv', args=[self.patient.id, self.pending_rdv.id])
        )
        self.assertRedirects(post_resp, reverse('list_patients'))
        self.assertFalse(Appointment.objects.filter(pk=self.pending_rdv.id).exists())
