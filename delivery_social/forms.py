import json
from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from .models import CustomerProfile, RestaurantProfile, FoodItem, Post

User = get_user_model()

class CustomerRegistrationForm(forms.ModelForm):
    name = forms.CharField(max_length=150, widget=forms.TextInput(attrs={
        'placeholder': 'Full Name',
        'class': 'form-input'
    }))
    email = forms.EmailField(required=False, widget=forms.EmailInput(attrs={
        'placeholder': 'Email Address',
        'class': 'form-input'
    }))
    phone_number = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'placeholder': 'Phone Number',
        'class': 'form-input'
    }))
    address = forms.CharField(widget=forms.Textarea(attrs={
        'placeholder': 'Full Delivery Address',
        'rows': 3,
        'class': 'form-input'
    }))
    pin_code = forms.CharField(max_length=10, widget=forms.TextInput(attrs={
        'placeholder': 'PIN Code',
        'class': 'form-input'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'placeholder': 'Password',
        'class': 'form-input'
    }))

    class Meta:
        model = User
        fields = ['username']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Choose Username', 'class': 'form-input'})
        }

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        phone_number = cleaned_data.get('phone_number')

        if not email and not phone_number:
            raise ValidationError("You must provide either an Email Address or Phone Number.")

        if email and User.objects.filter(email=email).exists():
            raise ValidationError("A user with this Email Address already exists.")
        
        if phone_number and User.objects.filter(phone_number=phone_number).exists():
            raise ValidationError("A user with this Phone Number already exists.")

        return cleaned_data

class RestaurantRegistrationForm(forms.ModelForm):
    restaurant_name = forms.CharField(max_length=150, widget=forms.TextInput(attrs={
        'placeholder': 'Restaurant Name',
        'class': 'form-input'
    }))
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'placeholder': 'Email Address',
        'class': 'form-input'
    }))
    phone_number = forms.CharField(widget=forms.TextInput(attrs={
        'placeholder': 'Phone Number',
        'class': 'form-input'
    }))
    address = forms.CharField(widget=forms.Textarea(attrs={
        'placeholder': 'Restaurant Address',
        'rows': 3,
        'class': 'form-input'
    }))
    pin_code = forms.CharField(max_length=10, widget=forms.TextInput(attrs={
        'placeholder': 'PIN Code',
        'class': 'form-input'
    }))
    menu_json = forms.CharField(required=False, widget=forms.Textarea(attrs={
        'placeholder': 'Optional: Paste Menu items in JSON format, e.g. [{"name": "Burger", "category": "Fast Food", "price": 9.99, "prep_time": 15}, ...]',
        'rows': 5,
        'class': 'form-input font-mono'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'placeholder': 'Password',
        'class': 'form-input'
    }))

    class Meta:
        model = User
        fields = ['username']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Choose Username', 'class': 'form-input'})
        }

    def clean_menu_json(self):
        menu_str = self.cleaned_data.get('menu_json')
        if not menu_str or menu_str.strip() == "":
            return "[]"
        try:
            data = json.loads(menu_str)
            if not isinstance(data, list):
                raise ValidationError("Menu JSON must be a list of items.")
            for idx, item in enumerate(data):
                if not isinstance(item, dict):
                    raise ValidationError(f"Item at index {idx} must be a JSON object.")
                required_fields = ['name', 'category', 'price']
                for f in required_fields:
                    if f not in item:
                        raise ValidationError(f"Item at index {idx} is missing required field '{f}'.")
            return menu_str
        except json.JSONDecodeError:
            raise ValidationError("Invalid JSON format. Please correct it.")

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        phone_number = cleaned_data.get('phone_number')

        if not email:
            raise ValidationError("Email Address is required.")
        if not phone_number:
            raise ValidationError("Phone Number is required.")

        if email and User.objects.filter(email=email).exists():
            raise ValidationError("A user with this Email Address already exists.")
        
        if phone_number and User.objects.filter(phone_number=phone_number).exists():
            raise ValidationError("A user with this Phone Number already exists.")

        return cleaned_data

class CustomerProfileForm(forms.ModelForm):
    name = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'form-input'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-input'}))
    phone_number = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-input'}))
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3, 'class': 'form-input'}))
    pin_code = forms.CharField(max_length=10, widget=forms.TextInput(attrs={'class': 'form-input'}))

    class Meta:
        model = CustomerProfile
        fields = ['name', 'address', 'pin_code']

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if self.user:
            self.fields['email'].initial = self.user.email
            self.fields['phone_number'].initial = self.user.phone_number

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exclude(id=self.user.id).exists():
            raise ValidationError("Email already in use.")
        return email

    def clean_phone_number(self):
        phone_number = self.cleaned_data.get('phone_number')
        if User.objects.filter(phone_number=phone_number).exclude(id=self.user.id).exists():
            raise ValidationError("Phone number already in use.")
        return phone_number

    def save(self, commit=True):
        profile = super().save(commit=False)
        if commit:
            profile.save()
            if self.user:
                self.user.email = self.cleaned_data.get('email')
                self.user.phone_number = self.cleaned_data.get('phone_number')
                self.user.save()
        return profile

class RestaurantProfileForm(forms.ModelForm):
    restaurant_name = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'form-input'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-input'}))
    phone_number = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-input'}))
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3, 'class': 'form-input'}))
    pin_code = forms.CharField(max_length=10, widget=forms.TextInput(attrs={'class': 'form-input'}))

    class Meta:
        model = RestaurantProfile
        fields = ['restaurant_name', 'address', 'pin_code']

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if self.user:
            self.fields['email'].initial = self.user.email
            self.fields['phone_number'].initial = self.user.phone_number

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exclude(id=self.user.id).exists():
            raise ValidationError("Email already in use.")
        return email

    def clean_phone_number(self):
        phone_number = self.cleaned_data.get('phone_number')
        if User.objects.filter(phone_number=phone_number).exclude(id=self.user.id).exists():
            raise ValidationError("Phone number already in use.")
        return phone_number

    def save(self, commit=True):
        profile = super().save(commit=False)
        if commit:
            profile.save()
            if self.user:
                self.user.email = self.cleaned_data.get('email')
                self.user.phone_number = self.cleaned_data.get('phone_number')
                self.user.save()
        return profile

class FoodItemForm(forms.ModelForm):
    class Meta:
        model = FoodItem
        fields = ['name', 'category', 'price', 'preparation_time', 'rating']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Item Name'}),
            'category': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Category (e.g. Pizza, Salad)'}),
            'price': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01', 'placeholder': 'Price (₹)'}),
            'preparation_time': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'Preparation Time (minutes)'}),
            'rating': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.1', 'min': '1.0', 'max': '5.0', 'placeholder': 'Rating (1.0 - 5.0)'}),
        }

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['content', 'image']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-input',
                'placeholder': "Share your food story, review, or experience...",
                'rows': 3
            }),
            'image': forms.FileInput(attrs={
                'class': 'file-input',
                'accept': 'image/*'
            })
        }
