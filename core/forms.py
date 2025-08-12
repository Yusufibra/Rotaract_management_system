from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User
from .models import Event
from .models import TRFDonation
from django import forms
from .models import SecretaryNote
from .models import Note


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['first_name','last_name',  'email', 'password1', 'password2', 'role']

        
class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'description', 'date', 'time', 'location']



class TRFDonationForm(forms.ModelForm):
    class Meta:
        model = TRFDonation
        fields = [ 'amount']

class SecretaryNoteForm(forms.ModelForm):
    class Meta:
        model = SecretaryNote
        fields = ['title', 'content']


class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['title', 'content']
