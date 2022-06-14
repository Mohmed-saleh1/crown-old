from admin_auto_filters.filters import AutocompleteFilter
from django.contrib import admin, messages
from django.contrib.admin import display

from django.forms import ModelChoiceField
from django import forms
from django.http import HttpResponseRedirect
from django.template.defaulttags import url
from django.utils.safestring import mark_safe
from rangefilter.filters import DateRangeFilter

from apps.reservation.forms import ReservationForm
from apps.reservation.models import Airport, Airline, Flight, Reservation
from apps.reservation.utils import ExcelExportAdmin, ExcelModelExportAdmin
from apps.trip.models import Country, City


class AirportForm(forms.ModelForm):
    country = ModelChoiceField(queryset=Country.objects.all())
    city = ModelChoiceField(queryset=City.objects.all())

    def __init__(self, *args, **kwargs):
        super(AirportForm, self).__init__(*args, **kwargs)

        country_list = [('', '---------')] + [(i.id, i.__str__()) for i in Country.objects.all()]
        try:
            self.initial['country'] = kwargs['instance'].city.country.id
        except:
            pass

        try:
            self.initial['city'] = kwargs['instance'].city.id
            city_init_form = [('', '---------')] + [(i.id, i.__str__()) for i in City.objects.filter(
                country=kwargs['instance'].city.country.id
            )]
        except:
            city_init_form = [('', '---------')]

        self.fields['country'].widget = forms.Select(
            attrs={
                'id': 'id_country',
                'onchange': 'getCity(this.value)',
                'style': 'width:300px'
            },
            choices=country_list,
        )
        self.fields['city'].widget = forms.Select(
            attrs={
                'id': 'id_city',
                'onchange': '',
                'style': 'width:300px'
            },
            choices=city_init_form
        )

    class Meta:
        model = Airport
        exclude = []


class AirportAdmin(admin.ModelAdmin):
    form = AirportForm

    list_display = ('code', 'name_en', 'name_ar', 'created_on')
    list_filter = ()
    search_fields = ['code', 'name_en', 'name_ar']

    def get_fields(self, request, obj=None, **kwargs):
        fields = super().get_fields(request, obj)
        fields.remove('country')
        fields.insert(fields.index('city'), 'country')

        return fields

    class Media:
        js = (
            "//ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
            "js/chained-area.js"
        )


admin.site.register(Airport, AirportAdmin)


class AirlineAdmin(admin.ModelAdmin):
    list_display = ('code', 'name_en', 'name_ar', 'created_on')
    list_filter = ()
    search_fields = ['code', 'name_en', 'name_ar']


admin.site.register(Airline, AirlineAdmin)


class FlightFilter(AutocompleteFilter):
    title = 'Flight'
    field_name = 'flight'


class ReservationAdmin(admin.ModelAdmin):
    list_display = ('id', 'get_from', 'get_to', 'get_departure', 'first_name', 'last_name', 'passport_num')
    list_filter = (FlightFilter, ('flight__departure_date', DateRangeFilter))
    search_fields = ['first_name', 'last_name', 'passport_num']
    autocomplete_fields = ['flight']

    @display(ordering='from', description='from')
    def get_from(self, reservation):
        return reservation.flight.from_airport.code

    @display(ordering='to', description='to')
    def get_to(self, reservation):
        return reservation.flight.to_airport.code

    @display(ordering='departure', description='departure')
    def get_departure(self, reservation):
        return reservation.flight.departure_d()


admin.site.register(Reservation, ReservationAdmin)


class FlightAdmin(ExcelModelExportAdmin):
    list_display = (
        'code', 'airline', 'from_airport', 'to_airport', 'departure_d', 'available')
    export_excel_fields = (
        'code', 'departure_d', 'available')
    list_filter = (('departure_date', DateRangeFilter), 'from_airport', 'to_airport')
    search_fields = ['code', 'from_airport__code', 'to_airport__code']

    def response_change(self, request, flight):
        if "_reservations" in request.POST:
            if flight:
                reservations = Reservation.objects.filter(flight=flight)
                if reservations:
                    ids = [reservation.id for reservation in list(reservations)]
                    response = self.export_model(Reservation, ids,
                                                 ['title', 'first_name', 'last_name', 'passport_num', 'date_of_birth',
                                                  'phone', 'flight__from_airport__code', 'flight__to_airport__code',
                                                  'flight__departure_d'],
                                                 ['Title', 'First Name', 'Last Name', 'Passport', 'DOB',
                                                  'Phone', 'FROM', 'TO', 'Departure'],
                                                 '{}_reservations'.format(flight.code),
                                                 [2000, 4000, 4000, 4000, 4000, 4000, 2000, 2000, 4000], )
                    if response:
                        return response
            self.message_user(request, "Something went wrong!", level=messages.ERROR)
            return HttpResponseRedirect(".")
        return super().response_change(request, flight)


admin.site.register(Flight, FlightAdmin)
