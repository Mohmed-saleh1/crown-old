from . import views
from django.urls import path

urlpatterns = [
    path('print/reservation/<reservation_id>', views.print_reservation_ticket, name='Print Reservation'),
    path('reservation', views.search_flight, name='Make Reservation'),
    path('search_result', views.search_result, name="Flights Search Result"),
    path('search_result/<int:from_airport>/<int:to_airport>/<int:persons>/<int:infants>/<str:departure_date>',
         views.search_result),
    path(
        'search_result/<int:from_airport>/<int:to_airport>/<int:persons>/<int:infants>/<str:departure_date>/<str:return_date>',
        views.search_result),
]
