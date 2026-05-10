from admin_auto_filters.filters import AutocompleteFilter
from django.contrib import admin, messages
from django.contrib.admin import display
from django.core.exceptions import ValidationError
from django.db.models import Q

from django.forms import ModelChoiceField
from django import forms
from django.http import HttpResponseRedirect
from django.template.defaulttags import url
from django.utils.safestring import mark_safe
from rangefilter.filters import DateRangeFilter

from apps.reservation.forms import ReservationForm
from apps.reservation.models import Airport, Airline, Flight, Reservation, ReservationGroup
from apps.reservation.utils import ExcelExportAdmin, ExcelModelExportAdmin
from apps.reservation.utils_pdf import html_to_docx, html_to_pdf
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


class DepartureFlightFilter(AutocompleteFilter):
    title = 'Departure Flight'
    field_name = 'flight_departure'


class ReturnFlightFilter(AutocompleteFilter):
    title = 'Return Flight'
    field_name = 'flight_return'


class ReservationAdmin(admin.ModelAdmin):
    list_display = (
    'id', 'title', 'first_name', 'last_name', 'passport_num', 'get_departure_flight', 'get_return_flight',
    'get_departure_date', 'get_return_date')
    list_filter = []
    search_fields = ['first_name', 'last_name', 'passport_num']
    readonly_fields = ('group',)

    @display(ordering='departure_flight', description='departure_flight')
    def get_departure_flight(self, reservation):
        return reservation.group.flight_departure

    @display(ordering='return_flight', description='return_flight')
    def get_return_flight(self, reservation):
        return reservation.group.flight_return

    @display(ordering='departure_date', description='departure_date')
    def get_departure_date(self, reservation):
        return reservation.group.flight_departure.departure_d()

    @display(ordering='return_date', description='return_date')
    def get_return_date(self, reservation):
        if reservation.group.flight_return:
            return reservation.group.flight_return.departure_d()
        else:
            return "-"

    def has_add_permission(self, request, obj=None):
        return False


admin.site.register(Reservation, ReservationAdmin)


class ReservationInlineFormset(forms.models.BaseInlineFormSet):
    def clean(self):
        try:
            count = len(self.forms)
            if count <= 0 or not self.forms[0].cleaned_data:
                raise ValidationError("")
        except Exception as e:
            msg = "Need to have at least 1 person reservation"
            raise ValidationError(msg)


class ReservationInline(admin.TabularInline):
    model = Reservation
    extra = 0
    form = ReservationForm
    formset = ReservationInlineFormset

    readonly_fields = ("print",)

    def print(self, obj):
        return mark_safe(
            '<a class="historylink print_reservation_ticket_button" href="/en/reservation/print/reservation/{}">PDF</a> '
            '<a class="historylink print_reservation_ticket_button" href="/en/reservation/print/reservation/{}?format=docx">Word</a>'.format(
                obj.id if obj.id else 0, obj.id if obj.id else 0))

    class Media:
        js = (
            "//ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
            "js/reservations.js"
        )

    print.short_description = 'print'
    print.allow_tags = True


class ReservationGroupAdmin(admin.ModelAdmin):
    list_display = (
    'id', 'reservation_name', 'flight_departure', 'flight_return', 'get_departure_date', 'get_return_date', 'persons',
    'infants', 'created_on')
    search_fields = ['flight_departure__code', 'flight_return__code']
    inlines = [ReservationInline]
    list_filter = [DepartureFlightFilter, ReturnFlightFilter]
    autocomplete_fields = ['flight_departure', 'flight_return']


    @display(ordering='departure_date', description='departure_date')
    def get_departure_date(self, group):
        return group.flight_departure.departure_d()

    @display(ordering='return_date', description='return_date')
    def get_return_date(self, group):
        if group.flight_return:
            return group.flight_return.departure_d()

    def get_form(self, request, obj=None, change=False, **kwargs):
        self.inlines[0].extra = 0
        return super().get_form(request, obj, change, **kwargs)


    def get_changeform_initial_data(self, request):
        data = dict()

        flight_departure = request.GET.get('flight_departure')
        flight_return = request.GET.get('flight_return')
        persons = request.GET.get('persons')
        infants = request.GET.get('infants')

        if flight_departure:
            data.update({
                'flight_departure': flight_departure
            })

        if flight_return:
            data.update({
                'flight_return': flight_return
            })

        extra = 0
        if persons:
            extra = extra + int(persons)

        if infants:
            extra = extra + int(infants)

        self.inlines[0].extra = extra

        return data

    def response_change(self, request, group):
        if "_print" in request.POST:
            if group:
                reservations = Reservation.objects.filter(group=group)
                if reservations:
                    data = {
                        "filename": "{}_{}_ticket".format(group.reservation_name(), group.flight_departure.code),
                        "reservations": reservations
                    }
                    response = html_to_pdf('reservation/pdf/group_ticket_en.html', data)
                    if response:
                        return response

            self.message_user(request, "Something went wrong!", level=messages.ERROR)
            return HttpResponseRedirect(".")
        if "_print_docx" in request.POST:
            if group:
                reservations = Reservation.objects.filter(group=group)
                if reservations:
                    data = {
                        "filename": "{}_{}_ticket".format(group.reservation_name(), group.flight_departure.code),
                        "reservations": reservations
                    }
                    response = html_to_docx('reservation/pdf/group_ticket_en.html', data)
                    if response:
                        return response

            self.message_user(request, "Something went wrong!", level=messages.ERROR)
            return HttpResponseRedirect(".")
        return super().response_change(request, group)


admin.site.register(ReservationGroup, ReservationGroupAdmin)


class FlightAdmin(ExcelModelExportAdmin):
    list_display = (
        'code', 'airline', 'from_airport', 'to_airport', 'departure_d', 'available')
    export_excel_fields = (
        'code', 'from_airport__code', 'to_airport__code', 'departure_d', 'available')
    list_filter = (('departure_date', DateRangeFilter), 'from_airport', 'to_airport')
    search_fields = ['code', 'from_airport__code', 'to_airport__code']

    def response_change(self, request, flight):
        if "_reservations" in request.POST:
            if flight:
                groups = ReservationGroup.objects.filter((Q(flight_departure=flight) | Q(flight_return=flight)))
                reservations = Reservation.objects.filter(group__in=groups)
                if reservations:
                    ids = [reservation.id for reservation in list(reservations)]
                    response = self.export_model(Reservation, ids,
                                                 ['title', 'first_name', 'last_name', 'passport_num', 'date_of_birth',
                                                  'phone', 'inv_num'],
                                                 ['Title', 'First Name', 'Last Name', 'Passport', 'DOB',
                                                  'Phone', 'Inventory'],
                                                 [flight.from_airport.code, flight.to_airport.code,
                                                  flight.departure_d()],
                                                 ['From', 'To', 'Departure Date'],
                                                 '{}_{}_{}_reservations'.format(flight.code, flight.from_airport,
                                                                                flight.to_airport),
                                                 [2000, 4000, 4000, 4000, 4000, 4000, 4000, 4000, 4000, 4000, 4000,
                                                  4000, 4000, 4000], )
                    if response:
                        return response
            self.message_user(request, "Something went wrong!", level=messages.ERROR)
            return HttpResponseRedirect(".")
        return super().response_change(request, flight)


admin.site.register(Flight, FlightAdmin)
