from django import forms
from .models import Medicine, Category

class MedicineForm(forms.ModelForm):
    class Meta:
        model = Medicine
        fields = ['name','description','category','price','expiry_date','stock','image','status']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Paracetamol 500mg'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description of the medicine'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0.00', 'step': '0.01'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0'}),
            'expiry_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def clean(self):
        from datetime import timedelta
        from django.utils import timezone
        cleaned_data = super().clean()
        expiry_date = cleaned_data.get('expiry_date')
        stock = cleaned_data.get('stock')
        self._warnings = []
        # Warn if expiry date is less than 1 month from today
        if expiry_date:
            min_expiry = timezone.now().date() + timedelta(days=30)
            if expiry_date < min_expiry:
                self._warnings.append('Expiry date is less than 1 month from today.')
        # Warn if stock is less than 10 units
        if stock is not None and stock < 10:
            self._warnings.append('Stock is less than 10 units.')
        return cleaned_data
    def get_warnings(self):
        return getattr(self, '_warnings', [])

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Pain Relief'}),
        }
