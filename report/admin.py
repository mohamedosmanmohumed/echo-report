from django.contrib import admin
from .models import PatientReport


@admin.register(PatientReport)
class PatientReportAdmin(admin.ModelAdmin):
    list_display = (
        'patient_name', 'reg_no', 'phone', 'ref_doctor', 'ef_percent', 'lvdd', 'tapse', 'created_at'
    )
    search_fields = ('patient_name', 'reg_no', 'phone', 'ref_doctor')
    list_filter = ('clinic_name', 'location', 'created_at')
