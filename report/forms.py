from django import forms
from .models import PatientReport


class PatientReportForm(forms.ModelForm):
    class Meta:
        model = PatientReport
        fields = [
            'patient_name', 'reg_no', 'phone', 'gender', 'ref_doctor', 'clinic_name', 'location',
            'ivsdd', 'ivssd', 'lvdd', 'lvsd', 'lvpwdd', 'lpwsd',
            'ef_percent', 'aod', 'lad', 'rad', 'rvd', 'tapse',
            'comment', 'conclusion', 'conclusion_hl_lines', 'conclusion_hl_color'
        ]
        widgets = {
            'patient_name': forms.TextInput(attrs={'class': 'form-control'}),
            'reg_no': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+252 6xx xxx xxx'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'ref_doctor': forms.TextInput(attrs={'class': 'form-control'}),
            'clinic_name': forms.TextInput(attrs={'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            # Integers only
            'ivsdd': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'inputmode': 'numeric'}),
            'ivssd': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'inputmode': 'numeric'}),
            'lvdd': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'inputmode': 'numeric'}),
            'lvsd': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'inputmode': 'numeric'}),
            'lvpwdd': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'inputmode': 'numeric'}),
            'lpwsd': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'inputmode': 'numeric'}),
            'ef_percent': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'inputmode': 'numeric'}),
            'aod': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'inputmode': 'numeric'}),
            'lad': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'inputmode': 'numeric'}),
            'rad': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'inputmode': 'numeric'}),
            'rvd': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'inputmode': 'numeric'}),
            'tapse': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'inputmode': 'numeric'}),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 6, 'maxlength': 1000, 'placeholder': 'Auto-generated; you may edit if needed (max 1000)', 'style': 'font-size:1.2rem; line-height:1.6;'}),
            'conclusion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'maxlength': 1000, 'style': 'font-size:1.05rem; line-height:1.5;'}),
            'conclusion_hl_lines': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 1,3', 'inputmode': 'numeric'}),
            'conclusion_hl_color': forms.TextInput(attrs={'class': 'form-control form-control-color', 'type': 'color'}),
        }

    def clean(self):
        cleaned = super().clean()
        # Ensure integers only: NumberInput + IntegerField already enforces this server-side.
        return cleaned
