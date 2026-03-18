from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    User,
    Hotel,
    Amenity,
    Room,
    RoomImage,
    Booking,
    Payment,
    Review,
    Wishlist,
    Notification
)

# -------------------------------------------------
# CUSTOM USER ADMIN
# -------------------------------------------------

class CustomUserAdmin(UserAdmin):

    model = User

    list_display = (
        "username",
        "email",
        "role",
        "phone",
        "is_staff",
        "is_active",
    )

    list_filter = ("role", "is_staff", "is_active")

    fieldsets = UserAdmin.fieldsets + (
        ("Additional Info", {
            "fields": (
                "role",
                "phone",
                "profile_image",
            )
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Additional Info", {
            "fields": (
                "role",
                "phone",
                "profile_image",
            )
        }),
    )

    search_fields = ("username", "email", "phone")

    ordering = ("username",)


admin.site.register(User, CustomUserAdmin)


# -------------------------------------------------
# HOTEL ADMIN
# -------------------------------------------------

@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "city",
        "hotel_admin",
        "rating",
        "status",
        "created_at",
    )

    list_filter = ("status", "city")

    search_fields = ("name", "city", "hotel_admin__username")

    ordering = ("-created_at",)


# -------------------------------------------------
# AMENITIES ADMIN
# -------------------------------------------------

@admin.register(Amenity)
class AmenityAdmin(admin.ModelAdmin):

    list_display = ("name",)

    search_fields = ("name",)


# -------------------------------------------------
# ROOM IMAGE INLINE
# -------------------------------------------------

class RoomImageInline(admin.TabularInline):

    model = RoomImage

    extra = 1


# -------------------------------------------------
# ROOM ADMIN
# -------------------------------------------------

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "hotel",
        "room_type",
        "price_per_night",
        "capacity",
        "total_rooms",
        "created_at",
    )

    list_filter = ("room_type", "hotel")

    search_fields = ("title", "hotel__name")

    inlines = [RoomImageInline]


# -------------------------------------------------
# ROOM IMAGE ADMIN
# -------------------------------------------------

@admin.register(RoomImage)
class RoomImageAdmin(admin.ModelAdmin):

    list_display = ("room", "image")


# -------------------------------------------------
# BOOKING ADMIN
# -------------------------------------------------

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "customer",
        "room",
        "check_in",
        "check_out",
        "guests",
        "total_price",
        "booking_status",
        "created_at",
    )

    list_filter = ("booking_status", "check_in", "check_out")

    search_fields = (
        "customer__username",
        "room__title",
        "room__hotel__name",
    )

    ordering = ("-created_at",)


# -------------------------------------------------
# PAYMENT ADMIN
# -------------------------------------------------

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):

    list_display = (
        "booking",
        "payment_method",
        "amount",
        "payment_status",
        "payment_date",
    )

    list_filter = ("payment_method", "payment_status")

    search_fields = ("transaction_id",)


# -------------------------------------------------
# REVIEW ADMIN
# -------------------------------------------------

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):

    list_display = (
        "customer",
        "hotel",
        "rating",
        "created_at",
    )

    list_filter = ("rating",)

    search_fields = (
        "customer__username",
        "hotel__name",
    )


# -------------------------------------------------
# WISHLIST ADMIN
# -------------------------------------------------

@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):

    list_display = (
        "customer",
        "hotel",
        "created_at",
    )

    search_fields = (
        "customer__username",
        "hotel__name",
    )


# -------------------------------------------------
# NOTIFICATION ADMIN
# -------------------------------------------------

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "title",
        "is_read",
        "created_at",
    )

    list_filter = ("is_read",)

    search_fields = ("title", "user__username")