from datetime import date, timedelta
from django.test import TestCase
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from .models import Specialty, Doctor, Patient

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
        # Date de naissance dans le futur doit lever une ValidationError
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
