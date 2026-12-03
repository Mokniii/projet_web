from django.db import models
from django.core.validators import FileExtensionValidator
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'En attente'
        CONFIRMED = 'CONFIRMED', 'Confirmé'
        CANCELLED = 'CANCELLED', 'Annulé'

    doctor = models.ForeignKey(
        'AccountApp.Doctor',
        on_delete=models.CASCADE,
        related_name='appointments',
        verbose_name='Médecin'
    )
    patient = models.ForeignKey(
        'AccountApp.Patient',
        on_delete=models.CASCADE,
        related_name='appointments',
        verbose_name='Patient'
    )
    reason = models.TextField(verbose_name='Motif')
    prescription = models.FileField(
        blank=True,
        upload_to='prescriptions/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf'])],
        verbose_name='Ordonnance'
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name='Statut'
    )
    duration_minutes = models.PositiveIntegerField(
        default=30,
        verbose_name='Durée (minutes)'
    )
    appointment_date = models.DateTimeField(verbose_name='Date du rendez-vous')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Créé le')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Modifié le')

    class Meta:
        verbose_name = "Rendez-vous"
        verbose_name_plural = "Rendez-vous"
        constraints = [
            models.UniqueConstraint(
                fields=['doctor', 'appointment_date'],
                name='unique_doctor_appointment_date'
            )
        ]
        ordering = ['appointment_date']

    def clean(self):
        super().clean()
        if self.appointment_date:
            if self.pk is None:
                if self.appointment_date <= timezone.now():
                    raise ValidationError({
                        'appointment_date': "La date du rendez-vous doit être postérieure à la date et l'heure actuelles."
                    })
            else:
                orig = Appointment.objects.filter(pk=self.pk).values('appointment_date').first()
                if orig and orig['appointment_date'] != self.appointment_date:
                    if self.appointment_date <= timezone.now():
                        raise ValidationError({
                            'appointment_date': "La date du rendez-vous doit être postérieure à la date et l'heure actuelles."
                        })

    def __str__(self):
        date_str = self.appointment_date.strftime('%d/%m/%Y %H:%M') if self.appointment_date else ''
        return f"{self.patient} avec Dr. {self.doctor.last_name} le {date_str}"

    def get_absolute_url(self):
        return reverse('appointment_detail', args=[str(self.id)])
