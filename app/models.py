from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


# -------------------------------------------------
# USER MODEL WITH RBAC
# -------------------------------------------------

class User(AbstractUser):

    ROLE_CHOICES = (
        ('superadmin', 'Super Admin'),
        ('hoteladmin', 'Hotel Admin'),
        ('customer', 'Customer'),
    )

    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=15, blank=True, null=True)
    profile_image = models.ImageField(upload_to="profiles/", blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.role})"


# -------------------------------------------------
# HOTEL MODEL
# -------------------------------------------------

class Hotel(models.Model):

    STATUS_CHOICES = (
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    )

    hotel_admin = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'hoteladmin'}
    )

    name = models.CharField(max_length=200)
    city = models.CharField(max_length=120)
    address = models.TextField()
    description = models.TextField()

    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=15)

    hotel_image = models.ImageField(
        upload_to="hotels/",
        blank=True,
        null=True
    )

    rating = models.FloatField(default=0)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# -------------------------------------------------
# AMENITIES
# -------------------------------------------------

class Amenity(models.Model):

    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# -------------------------------------------------
# ROOM MODEL
# -------------------------------------------------

class Room(models.Model):

    ROOM_TYPE = (
        ('single', 'Single'),
        ('double', 'Double'),
        ('deluxe', 'Deluxe'),
        ('suite', 'Suite'),
    )

    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE)

    room_type = models.CharField(max_length=20, choices=ROOM_TYPE)

    title = models.CharField(max_length=200)

    description = models.TextField()

    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)

    capacity = models.IntegerField()

    total_rooms = models.IntegerField()

    amenities = models.ManyToManyField(Amenity, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.hotel.name} - {self.room_type}"


# -------------------------------------------------
# ROOM IMAGES
# -------------------------------------------------

class RoomImage(models.Model):

    room = models.ForeignKey(Room, on_delete=models.CASCADE)

    image = models.ImageField(upload_to="rooms/")

    def __str__(self):
        return f"Image for {self.room}"


# -------------------------------------------------
# BOOKING MODEL
# -------------------------------------------------

class Booking(models.Model):

    BOOKING_STATUS = (
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed')
    )

    customer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    guest_name = models.CharField(max_length=200, blank=True)
    guest_phone = models.CharField(max_length=20, blank=True)

    room = models.ForeignKey(Room, on_delete=models.CASCADE)

    check_in = models.DateField()
    check_out = models.DateField()

    guests = models.IntegerField()

    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    booking_status = models.CharField(
        max_length=20,
        choices=BOOKING_STATUS,
        default="confirmed"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Booking #{self.id}"


# -------------------------------------------------
# PAYMENT MODEL (DUMMY)
# -------------------------------------------------

class Payment(models.Model):

    PAYMENT_METHOD = (
        ('card', 'Card'),
        ('upi', 'UPI'),
        ('netbanking', 'Net Banking'),
        ('cod', 'Pay at Hotel'),
    )

    PAYMENT_STATUS = (
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    )

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE)

    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD)

    amount = models.DecimalField(max_digits=10, decimal_places=2)

    transaction_id = models.CharField(max_length=200, blank=True, null=True)

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='pending'
    )

    payment_date = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Payment for Booking {self.booking.id}"


# -------------------------------------------------
# REVIEWS
# -------------------------------------------------

class Review(models.Model):

    customer = models.ForeignKey(User, on_delete=models.CASCADE)

    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE)

    rating = models.IntegerField()

    comment = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer.username} review for {self.hotel.name}"


# -------------------------------------------------
# WISHLIST
# -------------------------------------------------

class Wishlist(models.Model):

    customer = models.ForeignKey(User, on_delete=models.CASCADE)

    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer.username} wishlist"


# -------------------------------------------------
# NOTIFICATIONS
# -------------------------------------------------

class Notification(models.Model):

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    title = models.CharField(max_length=200)

    message = models.TextField()

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.user.username}"