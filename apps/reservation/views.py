from datetime import datetime

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.shortcuts import render

from apps.reservation import models
from apps.reservation.models import Reservation
from apps.reservation.utils_pdf import html_to_docx, html_to_pdf


def context_data():
    context = {
        'page_name': '',
        'page_title': '',
        'system_name': 'Airlines Reservation Managament System',
        'topbar': True,
        'footer': True,
    }

    return context


@login_required
def print_reservation_ticket(request, reservation_id):
    reservations = Reservation.objects.filter(id=int(reservation_id))
    if reservations:
        reservation = reservations[0]
        ctx = {
            "filename": "{}_{}_{}_ticket".format(
                reservation.first_name,
                reservation.last_name,
                reservation.group.flight_departure.code,
            ),
            "reservation": reservation,
        }
        fmt = (request.GET.get('format') or 'pdf').lower()
        if fmt in ('docx', 'word'):
            response = html_to_docx('reservation/pdf/ticket_en.html', ctx)
        else:
            response = html_to_pdf('reservation/pdf/ticket_en.html', ctx)
        if response:
            return response
    return HttpResponseRedirect(".")


@login_required
def search_flight(request):
    context = context_data()
    context['page'] = 'Search Available Flight'
    airlines = models.Airline.objects.filter(status=1).all()
    airports = models.Airport.objects.filter(status=1).all()
    context['airlines'] = airlines
    context['airports'] = airports

    return render(request, 'reservation/search_flight.html', context)


@login_required
def search_flight(request):
    context = context_data()
    airlines = models.Airline.objects.filter(status=1).all()
    airports = models.Airport.objects.filter(status=1).all()
    context['airlines'] = airlines
    context['airports'] = airports

    return render(request, 'reservation/search_flight.html', context)


@login_required
def search_result(request, from_airport=None, to_airport=None, persons=None, infants=None, departure_date=None,
                  return_date=None):
    context = context_data()

    departure_d = datetime.strptime(departure_date, "%Y-%m-%d")
    year = departure_d.strftime("%Y")
    month = departure_d.strftime("%m")
    day = departure_d.strftime("%d")

    flights = models.Flight.objects.filter(status=1, from_airport=from_airport, to_airport=to_airport,
                                           departure_date__year=year,
                                           departure_date__month=month,
                                           departure_date__day=day,
                                           ).order_by(
        'departure_date').all()

    flights_departure = []
    for flight in flights:
        if flight.available() >= persons:
            flights_departure.append(flight)

    context['flights_departure'] = flights_departure
    context['two_way'] = False

    if return_date:
        return_d = datetime.strptime(return_date, "%Y-%m-%d")
        year = return_d.strftime("%Y")
        month = return_d.strftime("%m")
        day = return_d.strftime("%d")

        flights = models.Flight.objects.filter(status=1, from_airport=to_airport,
                                               to_airport=from_airport,
                                               departure_date__year=year,
                                               departure_date__month=month,
                                               departure_date__day=day,
                                               ).order_by(
            'departure_date').all()

        flights_return = []
        for flight in flights:
            if flight.available() >= persons:
                flights_return.append(flight)

        context['flights_return'] = flights_return
        context['two_way'] = True

    context['persons'] = persons
    context['infants'] = infants

    request.session['persons'] = persons
    request.session['infants'] = infants

    return render(request, 'reservation/search_result.html', context)
