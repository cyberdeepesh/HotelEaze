from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import *


INPUT_CLASS = "w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"


class RegisterForm(UserCreationForm):

    username = forms.CharField(
        widget=forms.TextInput(attrs={
            "class": INPUT_CLASS,
            "placeholder": "Username"
        })
    )

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            "class": INPUT_CLASS,
            "placeholder": "Email address"
        })
    )

    phone = forms.CharField(
        widget=forms.TextInput(attrs={
            "class": INPUT_CLASS,
            "placeholder": "Phone number"
        })
    )

    role = forms.ChoiceField(
        choices=(
            ("customer", "Customer"),
            ("hoteladmin", "Hotel Admin")
        ),
        widget=forms.Select(attrs={
            "class": INPUT_CLASS
        })
    )

    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": INPUT_CLASS,
            "placeholder": "Password"
        })
    )

    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": INPUT_CLASS,
            "placeholder": "Confirm password"
        })
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "phone",
            "role",
            "password1",
            "password2"
        ]


class LoginForm(AuthenticationForm):

    username = forms.CharField(
        widget=forms.TextInput(attrs={
            "class": INPUT_CLASS,
            "placeholder": "Username"
        })
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": INPUT_CLASS,
            "placeholder": "Password"
        })
    )
    

from django.forms import ModelForm


class HotelForm(ModelForm):

    class Meta:
        model = Hotel
        fields = [
            "name",
            "city",
            "address",
            "description",
            "contact_email",
            "contact_phone",
            "hotel_image",
        ]

class RoomForm(ModelForm):

    class Meta:
        model = Room
        fields = [
            "hotel",
            "room_type",
            "title",
            "description",
            "price_per_night",
            "capacity",
            "total_rooms",
            "amenities",
        ]

    def __init__(self, *args, **kwargs):

        user = kwargs.pop("user", None)

        super().__init__(*args, **kwargs)

        if user:
            self.fields["hotel"].queryset = Hotel.objects.filter(
                hotel_admin=user,
                status="approved"
            )
            
class AdminBookingForm(forms.ModelForm):

    customer = forms.ModelChoiceField(
        queryset=User.objects.filter(role="customer"),
        required=False
    )

    guest_name = forms.CharField(required=False)
    guest_phone = forms.CharField(required=False)

    class Meta:
        model = Booking
        fields = [
            "customer",
            "guest_name",
            "guest_phone",
            "room",
            "check_in",
            "check_out",
            "guests"
        ]

        widgets = {
            "check_in": forms.DateInput(attrs={"type": "date"}),
            "check_out": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):

        user = kwargs.pop("user", None)

        super().__init__(*args, **kwargs)

        if user:
            self.fields["room"].queryset = Room.objects.filter(
                hotel__hotel_admin=user
            )