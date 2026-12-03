from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinLengthValidator, RegexValidator
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone

phone_regex = RegexValidator(
    regex=r'^\d{8}$',
    message="Le numéro de téléphone doit comporter exactement 8 chiffres."
)

cin_regex = RegexValidator(
    regex=r'^\d{8}$',
    message="Le numéro de CIN doit comporter exactement 8 chiffres."
)

def validate_past_date(value):
    if value >= timezone.localdate():
        raise ValidationError("La date de naissance doit être antérieure à la date du jour.")


class User(AbstractUser):
    pass


class Specialty(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name = "Spécialité"
        verbose_name_plural = "Spécialités"
        ordering = ['name']

    def __str__(self):
        return self.name


class Doctor(User):
    license_number = models.CharField(
        max_length=6,
        unique=True,
        validators=[MinLengthValidator(6)]
    )
    phone = models.CharField(max_length=8, validators=[phone_regex])
    specialties = models.ManyToManyField(Specialty, related_name="doctors")

    class Meta:
        verbose_name = "Médecin"
        verbose_name_plural = "Médecins"
        ordering = ['last_name']

    def __str__(self):
        return f"Dr. {self.last_name} {self.first_name}"

    def get_absolute_url(self):
        return reverse('detail_medecin', args=[str(self.id)])


class Patient(User):
    national_id = models.CharField(
        max_length=8,
        unique=True,
        validators=[cin_regex]
    )
    phone = models.CharField(max_length=8, validators=[phone_regex])
    birth_date = models.DateField(validators=[validate_past_date])

    class Meta:
        verbose_name = "Patient"
        verbose_name_plural = "Patients"
        ordering = ['last_name']

    def __str__(self):
        return f"{self.last_name} {self.first_name}"
