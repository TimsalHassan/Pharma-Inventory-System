from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Address


class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        fields = ['label','first_name','last_name','email','address','phone','zipcode','state','country','is_default']
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for fname, field in self.fields.items():
            if isinstance(field.widget, (forms.TextInput, forms.EmailInput, forms.NumberInput, forms.Textarea, forms.CheckboxInput, forms.Select)):
                field.widget.attrs.update({'class': 'form-control'})
                # sensible placeholders
                if fname == 'label':
                    field.widget.attrs.setdefault('placeholder', 'Home / Work / Office')
                if fname == 'first_name':
                    field.widget.attrs.setdefault('placeholder', 'First name')
                if fname == 'last_name':
                    field.widget.attrs.setdefault('placeholder', 'Last name')
                if fname == 'email':
                    field.widget.attrs.setdefault('placeholder', 'you@example.com')
                if fname == 'address':
                    field.widget.attrs.setdefault('placeholder', 'Street, building, apartment (optional)')
                if fname == 'phone':
                    field.widget.attrs.setdefault('placeholder', '+1 555 555 5555')
                if fname == 'zipcode':
                    field.widget.attrs.setdefault('placeholder', 'Postal / ZIP code')
                if fname == 'state':
                    field.widget.attrs.setdefault('placeholder', 'State / Province')
                if fname == 'country':
                    field.widget.attrs.setdefault('placeholder', 'Country')
        # checkbox should not have form-control class
        if 'is_default' in self.fields:
            self.fields['is_default'].widget.attrs.pop('class', None)


class UserRegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username','email','password1','password2')
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com'}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # apply Bootstrap classes and placeholders
        self.fields['username'].widget = forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'username'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm Password'})
        # email widget already defined; ensure consistent class
        self.fields['email'].widget.attrs.update({'class': 'form-control', 'placeholder': 'you@example.com'})


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('username','email','avatar','address','phone')
        widgets = {
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Your address'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your phone number'}),
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'username'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com'}),
            'avatar': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # ensure consistent classes for any field not covered by widgets
        for fname, field in self.fields.items():
            if isinstance(field.widget, (forms.TextInput, forms.EmailInput, forms.NumberInput, forms.Textarea, forms.FileInput, forms.Select)):
                field.widget.attrs.setdefault('class', 'form-control')


class UserRoleForm(forms.ModelForm):
    """Admin-only form to manage user roles"""
    class Meta:
        model = User
        fields = ('role',)
        widgets = {
            'role': forms.Select(attrs={'class': 'form-select'}),
        }
