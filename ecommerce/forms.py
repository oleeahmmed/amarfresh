from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from .models import Order
from django.core.validators import RegexValidator

class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-primary',
            'placeholder': 'Username or Email'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-primary',
            'placeholder': '••••••••'
        })
    )

class OrderForm(forms.ModelForm):
    DELIVERY_CHOICES = [
        ('inside_dhaka', 'ঢাকার ভিতরে'),
        ('outside_dhaka', 'ঢাকার বাইরে'),
    ]
    
    delivery_location = forms.ChoiceField(
        choices=DELIVERY_CHOICES,
        initial='inside_dhaka',
        required=True,
        widget=forms.Select(attrs={
            'class': 'w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-green-500',
            'id': 'deliveryLocation'
        }),
        label='ডেলিভারি এলাকা',
    )
    
    class Meta:
        model = Order
        fields = ['full_name', 'email', 'phone', 'address', 'special_instructions']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'w-full border border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-green-500',
                'placeholder': 'আপনার সম্পূর্ণ নাম লিখুন',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full border border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-green-500',
                'placeholder': 'example@email.com',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'w-full border border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-green-500',
                'placeholder': '01XXXXXXXXX',
                'type': 'tel',
                'inputmode': 'numeric',
            }),
            'address': forms.Textarea(attrs={
                'class': 'w-full border border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-green-500 resize-none',
                'rows': 3,
                'placeholder': 'বাসা/রোড নং, এলাকা, থানা',
            }),
            'special_instructions': forms.Textarea(attrs={
                'class': 'w-full border border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-green-500 resize-none',
                'rows': 2,
                'placeholder': 'বিশেষ নির্দেশনা (ঐচ্ছিক)'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['full_name'].required = True
        self.fields['phone'].required = True
        self.fields['address'].required = True
        self.fields['email'].required = False
        self.fields['special_instructions'].required = False
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '')
        phone = ''.join(c for c in phone if c.isdigit())
        
        if phone.startswith('880'):
            phone = '0' + phone[3:]
        
        if len(phone) != 11:
            raise forms.ValidationError('১১ ডিজিটের নম্বর দিন')
        
        if not phone.startswith('01'):
            raise forms.ValidationError('০১ দিয়ে শুরু করুন')
        
        # Second digit validation REMOVE করলাম
        
        return phone
        
        return phone
class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-primary'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-primary'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-primary'
            }),
        }