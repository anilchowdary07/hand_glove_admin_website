from django import forms
from core.models import (
    User, MedicalProfile, HandScan, Measurement,
    Order, GestureProfile, Feedback, SOSAlert, Shipment
)


class LoginForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Enter your username',
            'autocomplete': 'username',
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Enter your password',
            'autocomplete': 'current-password',
        })
    )


class OrderStatusForm(forms.Form):
    status = forms.ChoiceField(choices=Order.STATUS_CHOICES, widget=forms.Select(attrs={
        'class': 'form-select',
    }))
    admin_notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-input',
            'rows': 3,
            'placeholder': 'Add admin notes...',
        })
    )


class ScanReviewForm(forms.Form):
    STATUS_CHOICES = [
        ('approved', 'Approve'),
        ('rejected', 'Reject'),
        ('rescan_requested', 'Request Rescan'),
    ]
    status = forms.ChoiceField(choices=STATUS_CHOICES, widget=forms.Select(attrs={
        'class': 'form-select',
    }))
    admin_notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-input',
            'rows': 3,
            'placeholder': 'Review notes...',
        })
    )


class GestureForm(forms.ModelForm):
    class Meta:
        model = GestureProfile
        fields = ['gesture_name', 'gesture_type', 'mapped_action', 'action_category', 'description', 'is_active']
        widgets = {
            'gesture_name': forms.TextInput(attrs={'class': 'form-input'}),
            'gesture_type': forms.Select(attrs={'class': 'form-select'}),
            'mapped_action': forms.TextInput(attrs={'class': 'form-input'}),
            'action_category': forms.TextInput(attrs={'class': 'form-input'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'rounded border-slate-300'}),
        }


class FeedbackResponseForm(forms.Form):
    admin_response = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-input',
            'rows': 3,
            'placeholder': 'Write your response...',
        })
    )
    status = forms.ChoiceField(choices=Feedback.STATUS_CHOICES, widget=forms.Select(attrs={
        'class': 'form-select',
    }))


class ShipmentForm(forms.ModelForm):
    class Meta:
        model = Shipment
        fields = ['tracking_number', 'carrier', 'status', 'estimated_delivery', 'notes']
        widgets = {
            'tracking_number': forms.TextInput(attrs={'class': 'form-input'}),
            'carrier': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'estimated_delivery': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }


class AdminProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-input'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input'}),
            'email': forms.EmailInput(attrs={'class': 'form-input'}),
            'phone': forms.TextInput(attrs={'class': 'form-input'}),
        }
