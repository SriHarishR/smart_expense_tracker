from django import forms # <--- CRITICAL: Ensures 'forms' is defined
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Expense # <--- CRITICAL: Ensures the model is available

class SignUpForm(UserCreationForm):
    """Custom form for user registration."""
    class Meta:
        model = User
        fields = ('username', 'email')

# --- This class must exist to fix the ImportError ---
class ExpenseForm(forms.ModelForm):
    """Form used by the ExpenseCreateView and ExpenseUpdateView."""
    class Meta:
        model = Expense
        # These fields match the ones used in views.py for the form
        fields = ['description', 'amount', 'date', 'notes'] 
        widgets = {
            # Fixes the "Enter a valid date" error by using HTML5 date input
            'date': forms.DateInput(attrs={'type': 'date'}), 
        }