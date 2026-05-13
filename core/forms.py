from django import forms
from django.contrib.auth.models import User
from .models import BoatmanProfile, Trip, MaintenanceLog, EmergencyAlert, Route
from django.utils import timezone


class BoatmanRegistrationForm(forms.ModelForm):
    username = forms.CharField(label="Username", widget=forms.TextInput(attrs={"placeholder": "আপনার নাম লিখুন"}))
    password = forms.CharField(label="Password", widget=forms.PasswordInput(attrs={"placeholder": "পাসওয়ার্ড দিন"}))
    first_name = forms.CharField(label="First Name", required=False)
    last_name = forms.CharField(label="Last Name", required=False)

    class Meta:
        model = BoatmanProfile
        fields = ["photo","phone","nid_number","boat_name","boat_type","boat_registration",
                  "home_ghat","emergency_contact","emergency_contact_name","license_number","years_experience"]
        widgets = {
            "photo": forms.FileInput(attrs={"accept": "image/*", "capture": "camera"}),
            "phone": forms.TextInput(attrs={"placeholder": "01XXXXXXXXX"}),
            "nid_number": forms.TextInput(attrs={"placeholder": "জাতীয় পরিচয়পত্র নম্বর"}),
            "boat_name": forms.TextInput(attrs={"placeholder": "নৌকার নাম"}),
            "home_ghat": forms.TextInput(attrs={"placeholder": "ঘাটের নাম"}),
            "emergency_contact": forms.TextInput(attrs={"placeholder": "01XXXXXXXXX"}),
        }


class TripForm(forms.ModelForm):
    class Meta:
        model = Trip
        fields = ["route","custom_start","custom_end","passenger_count","fare",
                  "departure_time","cargo_weight_kg","weather_condition","notes"]
        widgets = {
            "departure_time": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
            "passenger_count": forms.NumberInput(attrs={"min": 0}),
            "fare": forms.NumberInput(attrs={"min": 0, "step": "0.01"}),
            "cargo_weight_kg": forms.NumberInput(attrs={"min": 0, "step": "0.1"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["departure_time"].input_formats = ["%Y-%m-%dT%H:%M"]
        self.fields["route"].empty_label = "-- রুট বেছে নিন / Select Route --"
        self.fields["route"].required = False


class MaintenanceForm(forms.ModelForm):
    class Meta:
        model = MaintenanceLog
        fields = ["maintenance_type","description","cost","date","mechanic_name",
                  "next_maintenance_date","photo","notes"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "next_maintenance_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 3}),
            "notes": forms.Textarea(attrs={"rows": 2}),
            "photo": forms.FileInput(attrs={"accept": "image/*", "capture": "camera"}),
            "cost": forms.NumberInput(attrs={"min": 0, "step": "0.01"}),
        }


class EmergencyAlertForm(forms.ModelForm):
    class Meta:
        model = EmergencyAlert
        fields = ["alert_type","location","latitude","longitude","description"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "location": forms.TextInput(attrs={"placeholder": "আপনার বর্তমান অবস্থান"}),
            "latitude": forms.HiddenInput(),
            "longitude": forms.HiddenInput(),
        }


class ProfileUpdateForm(forms.ModelForm):
    first_name = forms.CharField(label="First Name", required=False)
    last_name = forms.CharField(label="Last Name", required=False)

    class Meta:
        model = BoatmanProfile
        fields = ["photo","phone","boat_name","boat_type","home_ghat",
                  "emergency_contact","emergency_contact_name","years_experience",
                  "license_number","boat_registration"]
        widgets = {
            "photo": forms.FileInput(attrs={"accept": "image/*", "capture": "camera"}),
        }
