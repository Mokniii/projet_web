from django.contrib import admin
from django.utils import timezone
from .models import Appointment


class AppointmentInline(admin.StackedInline):
    model = Appointment
    extra = 0
    fk_name = 'patient'
    fields = ('doctor', 'appointment_date', 'duration_minutes', 'status', 'reason', 'prescription')
    autocomplete_fields = ('doctor',)


class DateRangeFilter(admin.SimpleListFilter):
    title = "date du rendez-vous"
    parameter_name = "date_range"

    def lookups(self, request, model_admin):
        return [
            ('today', "Aujourd'hui"),
            ('this_week', "Cette semaine"),
            ('upcoming', "À venir"),
        ]

    def queryset(self, request, queryset):
        now = timezone.now()
        today = timezone.localdate()
        if self.value() == 'today':
            return queryset.filter(appointment_date__date=today)
        if self.value() == 'this_week':
            start_week = today - timezone.timedelta(days=today.weekday())
            end_week = start_week + timezone.timedelta(days=6)
            return queryset.filter(appointment_date__date__range=[start_week, end_week])
        if self.value() == 'upcoming':
            return queryset.filter(appointment_date__gt=now)
        return queryset


@admin.action(description="Confirmer les rendez-vous sélectionnés")
def confirm_appointments(modeladmin, request, queryset):
    queryset.update(status=Appointment.Status.CONFIRMED)


@admin.action(description="Annuler les rendez-vous sélectionnés")
def cancel_appointments(modeladmin, request, queryset):
    queryset.update(status=Appointment.Status.CANCELLED)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('appointment_date', 'doctor', 'patient', 'duration_minutes', 'status')
    list_filter = ('status', 'doctor', DateRangeFilter)
    search_fields = (
        'patient__last_name',
        'patient__national_id',
        'doctor__last_name',
        'doctor__license_number'
    )
    ordering = ('-appointment_date',)
    readonly_fields = ('created_at', 'updated_at')
    autocomplete_fields = ('doctor', 'patient')
    fieldsets = (
        ("Participants", {"fields": ("doctor", "patient")}),
        ("Planification", {"fields": ("appointment_date", "duration_minutes", "status")}),
        ("Dossier", {"fields": ("reason", "prescription")}),
        ("Suivi", {"fields": ("created_at", "updated_at")}),
    )
    actions = [confirm_appointments, cancel_appointments]
