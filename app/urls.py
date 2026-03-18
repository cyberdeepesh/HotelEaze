from django.urls import path
from . import views

urlpatterns = [
    # authentication
    path(
        "register/",
         views.register_view,
          name="register"
          ),
    path(
        "login/",
         views.login_view,
          name="login"
          ),
    path(
        "logout/",
         views.logout_view,
          name="logout"
          ),

    # dashboards
    path(
        "hoteladmin/dashboard/",
         views.hoteladmin_dashboard,
          name="hoteladmin_dashboard"
          ),
    path(
        "",
         views.customer_dashboard,
          name="customer_dashboard"
          ),

    # hotel management
    path(
        "hoteladmin/hotels/",
        views.hotel_list,
        name="hotel_list"
    ),

    path(
        "hoteladmin/hotel/create/",
        views.hotel_create,
        name="hotel_create"
    ),

    path(
        "hoteladmin/hotel/<int:id>/edit/",
        views.hotel_edit,
        name="hotel_edit"
    ),

    # room management
    path(
        "hoteladmin/rooms/",
        views.room_list,
        name="room_list"
    ),

    path(
        "hoteladmin/room/create/",
        views.room_create,
        name="room_create"
    ),

    path(
        "hoteladmin/room/<int:id>/edit/",
        views.room_edit,
        name="room_edit"
    ),

    # booking management
    path(
        "hoteladmin/bookings/",
        views.hotel_bookings,
        name="hotel_bookings"
    ),
    
    path(
    "hoteladmin/booking/create/",
    views.admin_create_booking,
    name="admin_create_booking"
    ),
    
    path(
    "hotel/<int:hotel_id>/",
    views.hotel_detail,
    name="hotel_detail"
    ),
    
    path(
    "booking/create/<int:room_id>/",
    views.create_booking,
    name="create_booking"
    ),

    path(
    "booking/success/<int:booking_id>/",
    views.booking_success,
    name="booking_success"
    ),
    
    path(
    "my-bookings/",
    views.my_bookings,
    name="my_bookings"
    ),
]
