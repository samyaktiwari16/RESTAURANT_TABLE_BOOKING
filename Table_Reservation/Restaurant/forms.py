from django import forms
from .models import Reservation
from django.utils import timezone
from datetime import datetime
from django.core.exceptions import ValidationError


class ReservationForm(forms.ModelForm):
    number_of_people = forms.IntegerField(min_value=1)
    
    def clean_phone(self):   
        phone = self.cleaned_data.get('phone')
        if not phone.isdigit() or len(phone)!=10:
            raise forms.ValidationError("Phone number should contain digits only.")
        return phone  

 
    def clean(self):
        cleaned_data = super().clean()
        date = cleaned_data.get('date')     
        time = cleaned_data.get('time')

        if date and time:
            reservation_datetime = datetime.combine(date, time)

            if timezone.is_aware(timezone.now()):
                reservation_datetime = timezone.make_aware(reservation_datetime, timezone.get_current_timezone())

            if reservation_datetime < timezone.now():
                raise forms.ValidationError("Reservation date and time cannot be in the past.")

        return cleaned_data
        
    class Meta:
        model = Reservation
        fields = ['fullname', 'phone', 'time', 'date', 'number_of_people', 'message']
        widgets = {
            'fullname': forms.TextInput(attrs={
                'placeholder': 'Full Name',
                'class': 'form-control',
            }),

            'date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',

            }),

            'time': forms.TimeInput(attrs={
                'type': 'time',
                'class': 'form-control',

            }),

            'phone': forms.NumberInput(attrs={
                'placeholder': 'Phone:94----43',
                'class': 'form-control',

            }),

            'number_of_people': forms.NumberInput(attrs={
                'placeholder': 'Number of People',
                'class': 'form-control',

            }),
            
            'message': forms.TextInput(attrs={
                'placeholder': 'Special Request',
                'class': 'form-control',
                
            }),
        }

