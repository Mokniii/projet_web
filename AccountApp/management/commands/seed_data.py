from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.utils import timezone
from AccountApp.models import Specialty, Doctor, Patient
from AppointmentApp.models import Appointment

User = get_user_model()


class Command(BaseCommand):
    help = "Initialise les données de test, superutilisateur, groupes et permissions"

    def handle(self, *args, **options):
        self.stdout.write("Initialisation des données...")

        # 1. Superutilisateur
        if not User.objects.filter(username="admin").exists():
            admin_user = User.objects.create_superuser(
                username="admin",
                email="admin@esprit.tn",
                password="admin",
                first_name="Admin",
                last_name="System"
            )
            self.stdout.write(self.style.SUCCESS("Superutilisateur 'admin' créé (mot de passe: 'admin')."))
        else:
            self.stdout.write("Superutilisateur 'admin' existe déjà.")

        # 2. Groupe 'Secrétaires'
        secretaires_group, _ = Group.objects.get_or_create(name="Secrétaires")

        # Permissions requises:
        # view, add, change sur Appointment (pas de delete)
        # view sur Doctor, Patient, Specialty
        app_ct = ContentType.objects.get_for_model(Appointment)
        doc_ct = ContentType.objects.get_for_model(Doctor)
        pat_ct = ContentType.objects.get_for_model(Patient)
        spe_ct = ContentType.objects.get_for_model(Specialty)

        target_perms = [
            Permission.objects.get(content_type=app_ct, codename="add_appointment"),
            Permission.objects.get(content_type=app_ct, codename="change_appointment"),
            Permission.objects.get(content_type=app_ct, codename="view_appointment"),
            Permission.objects.get(content_type=doc_ct, codename="view_doctor"),
            Permission.objects.get(content_type=pat_ct, codename="view_patient"),
            Permission.objects.get(content_type=spe_ct, codename="view_specialty"),
        ]
        secretaires_group.permissions.set(target_perms)
        self.stdout.write(self.style.SUCCESS("Groupe 'Secrétaires' configuré avec les permissions requises."))

        # 3. Compte 'secretaire1'
        if not User.objects.filter(username="secretaire1").exists():
            secretaire = User.objects.create_user(
                username="secretaire1",
                email="secretaire1@cabinet.tn",
                password="secretaire123",
                first_name="Sarra",
                last_name="Ben Amor",
                is_staff=True,
                is_superuser=False
            )
            secretaire.groups.add(secretaires_group)
            self.stdout.write(self.style.SUCCESS("Compte 'secretaire1' créé (mot de passe: 'secretaire123')."))
        else:
            sec = User.objects.get(username="secretaire1")
            sec.groups.add(secretaires_group)
            self.stdout.write("Compte 'secretaire1' existe déjà.")

        # 4. Spécialités (5 minimum)
        specialties_names = [
            "Cardiologie",
            "Dermatologie",
            "Pédiatrie",
            "Ophtalmologie",
            "Neurologie",
        ]
        specialties = {}
        for name in specialties_names:
            spe, _ = Specialty.objects.get_or_create(name=name)
            specialties[name] = spe
        self.stdout.write(self.style.SUCCESS("5 spécialités enregistrées."))

        # 5. Médecins (5 minimum)
        doctors_data = [
            {
                "username": "dr_gharbi",
                "first_name": "Ahmed",
                "last_name": "Gharbi",
                "email": "ahmed.gharbi@cabinet.tn",
                "license_number": "100001",
                "phone": "20111222",
                "specialties": ["Cardiologie"],
            },
            {
                "username": "dr_trabelsi",
                "first_name": "Salma",
                "last_name": "Trabelsi",
                "email": "salma.trabelsi@cabinet.tn",
                "license_number": "100002",
                "phone": "21222333",
                "specialties": ["Dermatologie"],
            },
            {
                "username": "dr_mansour",
                "first_name": "Karim",
                "last_name": "Mansour",
                "email": "karim.mansour@cabinet.tn",
                "license_number": "100003",
                "phone": "22333444",
                "specialties": ["Pédiatrie"],
            },
            {
                "username": "dr_chaabane",
                "first_name": "Sonia",
                "last_name": "Chaabane",
                "email": "sonia.chaabane@cabinet.tn",
                "license_number": "100004",
                "phone": "23444555",
                "specialties": ["Ophtalmologie"],
            },
            {
                "username": "dr_bouazizi",
                "first_name": "Mehdi",
                "last_name": "Bouazizi",
                "email": "mehdi.bouazizi@cabinet.tn",
                "license_number": "100005",
                "phone": "24555666",
                "specialties": ["Neurologie"],
            },
        ]

        doctors = []
        for d in doctors_data:
            doc = Doctor.objects.filter(username=d["username"]).first()
            if not doc:
                doc = Doctor.objects.create_user(
                    username=d["username"],
                    first_name=d["first_name"],
                    last_name=d["last_name"],
                    email=d["email"],
                    password="password123",
                    license_number=d["license_number"],
                    phone=d["phone"]
                )
                for s_name in d["specialties"]:
                    doc.specialties.add(specialties[s_name])
            doctors.append(doc)
        self.stdout.write(self.style.SUCCESS("5 médecins enregistrés."))

        # 6. Patients (5 minimum)
        patients_data = [
            {
                "username": "patient_mali",
                "first_name": "Mohamed",
                "last_name": "Ali",
                "email": "m.ali@gmail.com",
                "national_id": "01234567",
                "phone": "98111222",
                "birth_date": date(1990, 5, 12),
            },
            {
                "username": "patient_fjaziri",
                "first_name": "Fatma",
                "last_name": "Jaziri",
                "email": "f.jaziri@gmail.com",
                "national_id": "02345678",
                "phone": "97222333",
                "birth_date": date(1985, 8, 20),
            },
            {
                "username": "patient_ykhelifi",
                "first_name": "Youssef",
                "last_name": "Khelifi",
                "email": "y.khelifi@gmail.com",
                "national_id": "03456789",
                "phone": "96333444",
                "birth_date": date(2000, 11, 3),
            },
            {
                "username": "patient_imejri",
                "first_name": "Ines",
                "last_name": "Mejri",
                "email": "i.mejri@gmail.com",
                "national_id": "04567890",
                "phone": "95444555",
                "birth_date": date(1995, 2, 18),
            },
            {
                "username": "patient_kayari",
                "first_name": "Khaled",
                "last_name": "Ayari",
                "email": "k.ayari@gmail.com",
                "national_id": "05678901",
                "phone": "94555666",
                "birth_date": date(1978, 9, 30),
            },
        ]

        patients = []
        for p in patients_data:
            pat = Patient.objects.filter(username=p["username"]).first()
            if not pat:
                pat = Patient.objects.create_user(
                    username=p["username"],
                    first_name=p["first_name"],
                    last_name=p["last_name"],
                    email=p["email"],
                    password="password123",
                    national_id=p["national_id"],
                    phone=p["phone"],
                    birth_date=p["birth_date"]
                )
            patients.append(pat)
        self.stdout.write(self.style.SUCCESS("5 patients enregistrés."))

        # 7. Rendez-vous (10 minimum)
        now = timezone.now()
        appointments_data = [
            # Passés
            {
                "doctor": doctors[0],
                "patient": patients[0],
                "reason": "Consultation cardiologique de routine et ECG.",
                "status": Appointment.Status.CONFIRMED,
                "duration_minutes": 30,
                "appointment_date": now - timedelta(days=5, hours=2),
            },
            {
                "doctor": doctors[1],
                "patient": patients[1],
                "reason": "Examen dermatologique pour lésion cutanée.",
                "status": Appointment.Status.CONFIRMED,
                "duration_minutes": 20,
                "appointment_date": now - timedelta(days=3, hours=4),
            },
            {
                "doctor": doctors[2],
                "patient": patients[2],
                "reason": "Vaccination et suivi de croissance pédiatrique.",
                "status": Appointment.Status.CANCELLED,
                "duration_minutes": 30,
                "appointment_date": now - timedelta(days=2, hours=1),
            },
            # Aujourd'hui
            {
                "doctor": doctors[0],
                "patient": patients[3],
                "reason": "Palpitations cardiaques et essoufflement à l'effort.",
                "status": Appointment.Status.CONFIRMED,
                "duration_minutes": 45,
                "appointment_date": now.replace(hour=14, minute=0, second=0, microsecond=0),
            },
            {
                "doctor": doctors[3],
                "patient": patients[4],
                "reason": "Contrôle de la vue et renouvellement de lunettes.",
                "status": Appointment.Status.PENDING,
                "duration_minutes": 25,
                "appointment_date": now.replace(hour=16, minute=30, second=0, microsecond=0),
            },
            # Cette semaine / À venir
            {
                "doctor": doctors[4],
                "patient": patients[0],
                "reason": "Migraines chroniques persistantes.",
                "status": Appointment.Status.PENDING,
                "duration_minutes": 40,
                "appointment_date": now + timedelta(days=1, hours=2),
            },
            {
                "doctor": doctors[1],
                "patient": patients[2],
                "reason": "Suivi de traitement pour acné sévère.",
                "status": Appointment.Status.CONFIRMED,
                "duration_minutes": 30,
                "appointment_date": now + timedelta(days=2, hours=3),
            },
            {
                "doctor": doctors[2],
                "patient": patients[3],
                "reason": "Contrôle annuel et bilan de santé pédiatrique.",
                "status": Appointment.Status.PENDING,
                "duration_minutes": 30,
                "appointment_date": now + timedelta(days=4, hours=1),
            },
            {
                "doctor": doctors[3],
                "patient": patients[1],
                "reason": "Sensation de sécheresse oculaire et picotements.",
                "status": Appointment.Status.CONFIRMED,
                "duration_minutes": 20,
                "appointment_date": now + timedelta(days=6, hours=5),
            },
            {
                "doctor": doctors[4],
                "patient": patients[4],
                "reason": "Bilan neurologique après épisode d'étourdissement.",
                "status": Appointment.Status.PENDING,
                "duration_minutes": 50,
                "appointment_date": now + timedelta(days=8, hours=2),
            },
        ]

        if Appointment.objects.count() < 10:
            for app_data in appointments_data:
                Appointment.objects.create(**app_data)
            self.stdout.write(self.style.SUCCESS("10 rendez-vous enregistrés."))
        else:
            self.stdout.write("Les rendez-vous existent déjà.")

        self.stdout.write(self.style.SUCCESS("Initialisation complète terminée avec succès !"))
