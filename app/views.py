from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .forms import *
from .models import *

# -----------------------------------------
# REGISTER
# -----------------------------------------

def register_view(request):

    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False)

            # hotel admins require approval
            if user.role == "hoteladmin":
                user.is_active = True

            user.save()

            return redirect("login")

    else:
        form = RegisterForm()

    return render(request, "register.html", {"form": form})


# -----------------------------------------
# LOGIN
# -----------------------------------------

def login_view(request):

    if request.method == "POST":

        form = LoginForm(request, data=request.POST)

        if form.is_valid():

            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")

            user = authenticate(username=username, password=password)

            if user is not None:

                login(request, user)

                if user.role == "hoteladmin":
                    return redirect("hoteladmin_dashboard")

                else:
                    return redirect("customer_dashboard")

    else:
        form = LoginForm()

    return render(request, "login.html", {"form": form})


# -----------------------------------------
# LOGOUT
# -----------------------------------------

def logout_view(request):

    logout(request)

    return redirect("login")


# -----------------------------------------
# DASHBOARDS
# -----------------------------------------

from django.db.models import Sum, Count
from django.utils.timezone import now
from datetime import date
@login_required
def hoteladmin_dashboard(request):

    if request.user.role != "hoteladmin":
        return redirect("login")

    hotel = Hotel.objects.filter(hotel_admin=request.user).first()

    if not hotel:
        return render(
            request,
            "hoteladmin_dashboard.html",
            {"hotel_exists": False}
        )

    rooms = Room.objects.filter(hotel=hotel)

    bookings = Booking.objects.filter(room__hotel=hotel)

    today = date.today()

    today_checkins = bookings.filter(check_in=today).count()

    today_checkouts = bookings.filter(check_out=today).count()

    active_guests = bookings.filter(
        check_in__lte=today,
        check_out__gte=today
    ).count()

    total_rooms = rooms.count()

    total_bookings = bookings.count()

    confirmed_bookings = bookings.filter(booking_status="confiirmed").count()

    revenue = Payment.objects.filter(
        booking__room__hotel=hotel,
        payment_status="PAID"
    ).aggregate(total=Sum("amount"))["total"] or 0

    recent_bookings = bookings.select_related(
        "room",
        "customer"
    ).order_by("-created_at")[:5]

    context = {
        "hotel_exists": True,
        "hotel": hotel,
        "total_rooms": total_rooms,
        "total_bookings": total_bookings,
        "confirmed_bookings": confirmed_bookings,
        "today_checkins": today_checkins,
        "today_checkouts": today_checkouts,
        "active_guests": active_guests,
        "revenue": revenue,
        "recent_bookings": recent_bookings
    }

    return render(
        request,
        "hoteladmin_dashboard.html",
        context
    )

from django.db.models import Min

@login_required
def customer_dashboard(request):


    hotels = (
        Hotel.objects
        .filter(status="approved")
        .annotate(min_price=Min("room__price_per_night"))
        .order_by("-rating")[:6]
    )

    context = {
        "hotels": hotels
    }
    if request.user.role != "customer":
        return redirect("login")

    return render(request, "customer_dashboard.html", context)

# ------------------------------------- 
# HOTEL LIST
# -------------------------------------

@login_required
def hotel_list(request):

    hotels = Hotel.objects.filter(hotel_admin=request.user)

    return render(
        request,
        "hotel_list.html",
        {"hotels": hotels}
    )


# -------------------------------------
# CREATE HOTEL
# -------------------------------------
def hotel_create(request):

    if request.method == "POST":

        form = HotelForm(request.POST, request.FILES)

        if form.is_valid():

            hotel = form.save(commit=False)
            hotel.hotel_admin = request.user
            hotel.save()

            return redirect("hotel_list")

    else:
        form = HotelForm()

    return render(request, "hotel_form.html", {"form": form})


# -------------------------------------
# EDIT HOTEL
# -------------------------------------

@login_required
def hotel_edit(request, id):

    hotel = get_object_or_404(Hotel, id=id, hotel_admin=request.user)

    if request.method == "POST":

        form = HotelForm(request.POST, instance=hotel)

        if form.is_valid():
            form.save()
            return redirect("hotel_list")

    else:
        form = HotelForm(instance=hotel)

    return render(
        request,
        "hotel_form.html",
        {"form": form}
    )


# -------------------------------------
# ROOM LIST
# -------------------------------------

@login_required
def room_list(request):

    rooms = Room.objects.filter(hotel__hotel_admin=request.user)

    return render(
        request,
        "room_list.html",
        {"rooms": rooms}
    )


# -------------------------------------
# CREATE ROOM
# -------------------------------------

@login_required
def room_create(request):

    if request.method == "POST":

        form = RoomForm(request.POST, user=request.user)

        if form.is_valid():
            images = request.FILES.getlist("room_images")

            for img in images:
                RoomImage.objects.create(room=room, image=img)
            form.save()
            return redirect("room_list")

    else:
        form = RoomForm(user=request.user)

    return render(request, "room_form.html", {"form": form})

# -------------------------------------
# EDIT ROOM
# -------------------------------------

@login_required
def room_edit(request, id):

    room = get_object_or_404(Room, id=id)

    if request.method == "POST":
        form = RoomForm(request.POST, instance=room, user=request.user)

        if form.is_valid():
            form.save()
            return redirect("room_list")

    else:
        form = RoomForm(instance=room, user=request.user)

    return render(request, "room_form.html", {"form": form})


# -------------------------------------
# HOTEL BOOKINGS
# -------------------------------------

@login_required
def hotel_bookings(request):

    bookings = Booking.objects.filter(
        room__hotel__hotel_admin=request.user
    )

    return render(
        request,
        "bookings.html",
        {"bookings": bookings}
    )

import random    
@login_required
def admin_create_booking(request):

    if request.user.role != "hoteladmin":
        return redirect("login")

    if request.method == "POST":

        form = AdminBookingForm(request.POST, user=request.user)

        if form.is_valid():

            booking = form.save(commit=False)

            customer = form.cleaned_data.get("customer")
            guest_name = form.cleaned_data.get("guest_name")
            guest_phone = form.cleaned_data.get("guest_phone")

            if customer:
                booking.customer = customer

            else:

                # create guest user
                random_number = random.randint(1000, 9999)

                username = f"guest_{random_number}"

                guest_user = User.objects.create(
                    username=username,
                    role="customer",
                    phone=guest_phone
                )

                booking.customer = guest_user
                booking.guest_name = guest_name
                booking.guest_phone = guest_phone

            # price calculation
            days = (booking.check_out - booking.check_in).days
            price = booking.room.price_per_night * days

            booking.total_price = price

            booking.save()

            return redirect("hotel_bookings")

    else:

        form = AdminBookingForm(user=request.user)

    return render(
        request,
        "create_booking.html",
        {"form": form}
    )    
    
def hotel_detail(request, hotel_id):

    hotel = get_object_or_404(
        Hotel,
        id=hotel_id,
        status="approved"
    )

    rooms = Room.objects.filter(hotel=hotel).prefetch_related("amenities")

    reviews = Review.objects.filter(
        hotel=hotel
    ).select_related("customer").order_by("-created_at")

    context = {
        "hotel": hotel,
        "rooms": rooms,
        "reviews": reviews
    }

    return render(
        request,
        "hotel_detail.html",
        context
    )
    
from datetime import datetime
@login_required
def create_booking(request, room_id):

    room = get_object_or_404(Room, id=room_id)

    if request.method == "POST":

        check_in = request.POST.get("check_in")
        check_out = request.POST.get("check_out")
        guests = int(request.POST.get("guests"))
        guest_name = request.POST.get("guest_name")
        guest_phone = request.POST.get("guest_phone")

        payment_method = request.POST.get("payment_method")

        check_in_date = datetime.strptime(check_in, "%Y-%m-%d").date()
        check_out_date = datetime.strptime(check_out, "%Y-%m-%d").date()

        nights = (check_out_date - check_in_date).days

        total_price = nights * room.price_per_night

        booking = Booking.objects.create(
            customer=request.user,
            guest_name=guest_name,
            guest_phone=guest_phone,
            room=room,
            check_in=check_in_date,
            check_out=check_out_date,
            guests=guests,
            total_price=total_price,
            booking_status="confirmed"
        )

        Payment.objects.create(
            booking=booking,
            payment_method=payment_method,
            amount=total_price,
            transaction_id="TXN" + str(booking.id),
            payment_status="success"
        )

        return redirect("booking_success", booking.id)

    context = {
        "room": room
    }

    return render(
        request,
        "c_create_booking.html",
        context
    )
    
@login_required
def booking_success(request, booking_id):

    booking = Booking.objects.get(id=booking_id)

    return render(
        request,
        "booking_success.html",
        {"booking": booking}
    )
    
@login_required
def my_bookings(request):

    bookings = (
        Booking.objects
        .filter(customer=request.user)
        .select_related("room", "room__hotel")
        .order_by("-created_at")
    )

    return render(
        request,
        "my_bookings.html",
        {"bookings": bookings}
    )
    