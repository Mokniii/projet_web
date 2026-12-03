from django import forms
from .models import Appointment


class AppointmentForm(forms.ModelForm):
    appointment_date = forms.DateTimeField(
        label="Date du rendez-vous",
        widget=forms.DateTimeInput(
            attrs={'type': 'datetime-local'},
            format='%Y-%m-%dT%H:%M'
        ),
        input_formats=['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M']
    )

    class Meta:
        model = Appointment
        fields = ['doctor', 'appointment_date', 'reason']
        widgets = {
            'reason': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Décrivez le motif de la consultation...'}),
        }


class AppointmentUpdateForm(forms.ModelForm):
    appointment_date = forms.DateTimeField(
        label="Date du rendez-vous",
        widget=forms.DateTimeInput(
            attrs={'type': 'datetime-local'},
            format='%Y-%m-%dT%H:%M'
        ),
        input_formats=['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M']
    )

    class Meta:
        model = Appointment
        fields = ['appointment_date', 'reason']
        widgets = {
            'reason': forms.Textarea(attrs={'rows': 4}),
        }
