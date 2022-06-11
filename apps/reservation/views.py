from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect

from apps.reservation.models import Reservation
from apps.reservation.utils_pdf import html_to_pdf


@login_required
def print_reservation_ticket(request, reservation_id):
    reservations = Reservation.objects.filter(id=int(reservation_id))
    if reservations:
        reservation = reservations[0]
        response = html_to_pdf('reservation/pdf/ticket_en.html', {
            "filename": "{}_{}_{}_ticket".format(reservation.first_name, reservation.last_name, reservation.flight.code),
            "reservation": reservation
        })
        if response:
            return response
    return HttpResponseRedirect(".")
