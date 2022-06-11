from . import views
from django.urls import path

urlpatterns = [
    path('print/reservation/<reservation_id>', views.print_reservation_ticket, name='Print Reservation'),
]
