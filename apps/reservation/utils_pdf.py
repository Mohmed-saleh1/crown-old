import math

from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.template import loader
from wkhtmltopdf import render_to_temporary_file, wkhtmltopdf

from apps.hotel.models import Room
from apps.trip.models import TripHotel, TripHotelGroup


def html_to_pdf(template, context=None):
    if context is None:
        context = {}

    template = loader.get_template(template)
    temp_file = render_to_temporary_file(template, context=context, dir="temp")

    try:
        pdf_output = wkhtmltopdf(pages=[temp_file.name], page_size='A4', margin_top='0in',
                                 margin_right='0in',
                                 margin_bottom='0in',
                                 margin_left='0in')
    except:
        pdf_output = None
    finally:
        temp_file.close()

    if pdf_output:
        response = HttpResponse(pdf_output, content_type='application/pdf')
        response['Content-Disposition'] = "attachment; filename=" + context['filename'] + '.pdf'
        return response
    return None
