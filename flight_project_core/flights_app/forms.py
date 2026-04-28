from django import forms

from django.contrib.auth.models import User


class UploadFileForm(forms.Form):
    file = forms.FileField()


class PredictForm(forms.Form):
    departure_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    booking_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
  
class SignUpForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']