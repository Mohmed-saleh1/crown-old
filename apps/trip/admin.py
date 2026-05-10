from clever_selects.form_fields import ChainedModelChoiceField, ChainedModelMultipleChoiceField
from django import forms
from django.contrib import admin, messages
from django.contrib.admin.widgets import RelatedFieldWidgetWrapper
from django.core.exceptions import ValidationError
from django.db.models import ManyToOneRel
from django.forms import ModelChoiceField, ModelMultipleChoiceField
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy
from dynamic_raw_id.admin import DynamicRawIDMixin
from nested_admin.nested import NestedModelAdmin, NestedTabularInline

from apps.hotel.models import Hotel, RoomCategory, RoomType
from apps.trip.models import Country, City, Place, Destination, Trip, TripHotel, TripIncluded, \
    TripNotIncluded, Included, TripType, TripHotelGroup, Area, TripHotelRate
from apps.trip.utils import html_to_docx, html_to_pdf
from django_admin_listfilter_dropdown.filters import RelatedDropdownFilter, ChoiceDropdownFilter, DropdownFilter


class CountryAdmin(admin.ModelAdmin):
    list_display = ('slug', 'name_en', 'name_ar', 'created_on')
    list_filter = ()
    search_fields = ['slug', 'name_en', 'name_ar']
    prepopulated_fields = {'slug': ('name_en',)}


admin.site.register(Country, CountryAdmin)


class CityAdmin(admin.ModelAdmin):
    list_display = ('slug', 'name_en', 'name_ar', 'created_on')
    list_filter = ()
    search_fields = ['slug', 'name_en', 'name_ar']
    prepopulated_fields = {'slug': ('name_en',)}
    autocomplete_fields = ['country']


admin.site.register(City, CityAdmin)


class AreaForm(forms.ModelForm):
    country = ModelChoiceField(queryset=Country.objects.all())
    city = ModelChoiceField(queryset=City.objects.all())

    def __init__(self, *args, **kwargs):
        super(AreaForm, self).__init__(*args, **kwargs)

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
        model = Area
        exclude = []


class AreaAdmin(admin.ModelAdmin):
    form = AreaForm

    list_display = ('slug', 'name_en', 'name_ar', 'created_on')
    list_filter = ()
    search_fields = ['slug', 'name_en', 'name_ar']
    prepopulated_fields = {'slug': ('name_en',)}
    autocomplete_fields = ['city']

    def has_add_permission(self, request):
        return True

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


admin.site.register(Area, AreaAdmin)


class PlaceForm(forms.ModelForm):
    country = ModelChoiceField(queryset=Country.objects.all())
    city = ModelChoiceField(queryset=City.objects.all())

    def __init__(self, *args, **kwargs):
        super(PlaceForm, self).__init__(*args, **kwargs)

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
        model = Place
        exclude = []


class PlaceAdmin(admin.ModelAdmin):
    form = PlaceForm
    list_display = ('slug', 'name_en', 'name_ar', 'created_on')
    list_filter = ()
    search_fields = ['slug', 'name_en', 'name_ar']
    prepopulated_fields = {'slug': ('name_en',)}
    autocomplete_fields = ['city']

    def has_add_permission(self, request):
        return True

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


admin.site.register(Place, PlaceAdmin)


class DestinationForm(forms.ModelForm):
    country = ModelChoiceField(queryset=Country.objects.all())
    city = ModelChoiceField(queryset=City.objects.all())
    place = ModelChoiceField(queryset=Place.objects.all())

    def __init__(self, *args, **kwargs):
        super(DestinationForm, self).__init__(*args, **kwargs)

        country_list = [('', '---------')] + [(i.id, i.__str__()) for i in Country.objects.all()]
        try:
            self.initial['country'] = kwargs['instance'].place.city.country.id
        except:
            pass

        try:
            self.initial['city'] = kwargs['instance'].place.city.id
            city_init_form = [('', '---------')] + [(i.id, i.__str__()) for i in City.objects.filter(
                country=kwargs['instance'].place.city.country.id
            )]
        except:
            city_init_form = [('', '---------')]

        try:
            rel = Destination._meta.get_field('place').remote_field
            self.fields['place'].widget = RelatedFieldWidgetWrapper(self.fields['place'].widget, rel, self.admin_site,
                                                                    can_change_related=True)

            self.fields['place'].widget.choices = [('', '---------')] + [(i.id, i.__str__()) for i in
                                                                         Place.objects.filter(city_id=kwargs[
                                                                             'instance'].place.city.id).all()]
            self.initial['place'] = kwargs['instance'].place.id
        except:
            pass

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
                'onchange': 'getPlace(this.value)',
                'style': 'width:300px'
            },
            choices=city_init_form
        )

    class Meta:
        model = Destination
        exclude = []


class CityListFilter(admin.SimpleListFilter):
    title = 'city'
    parameter_name = 'place__city__id'
    related_filter_parameter = 'place__city__country__id__exact'

    def lookups(self, request, model_admin):
        list_of_questions = []
        queryset = City.objects.order_by('country_id')
        if self.related_filter_parameter in request.GET:
            queryset = queryset.filter(country_id=request.GET[self.related_filter_parameter])
        for city in queryset:
            list_of_questions.append(
                (str(city.id), city.__str__())
            )
        return sorted(list_of_questions, key=lambda tp: tp[1])

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(place__city_id=self.value())
        return queryset


class DestinationAdmin(admin.ModelAdmin):
    form = DestinationForm
    list_display = ('slug', 'title_en', 'title_ar', 'created_on')
    list_filter = (('place__city__country', RelatedDropdownFilter), CityListFilter)
    search_fields = ['slug', 'title_en', 'title_ar']
    prepopulated_fields = {'slug': ('title_en',)}
    autocomplete_fields = ['place']

    def __init__(self, model, admin_site):
        self.form.admin_site = admin_site
        super(DestinationAdmin, self).__init__(model, admin_site)

    def get_fields(self, request, obj=None, **kwargs):
        fields = super().get_fields(request, obj)
        fields.remove('city')
        fields.insert(fields.index('place'), 'city')

        fields.remove('country')
        fields.insert(fields.index('city'), 'country')

        return fields

    class Media:
        js = (
            "//ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
            "js/chained-area.js"
        )


admin.site.register(Destination, DestinationAdmin)


class TripTypeAdmin(admin.ModelAdmin):
    list_display = ('slug', 'name_en', 'name_ar', 'status', 'created_on')
    list_filter = ("status",)
    search_fields = ['slug', 'name_en', 'name_ar']
    prepopulated_fields = {'slug': ('name_en',)}


admin.site.register(TripType, TripTypeAdmin)


class IncludedAdmin(admin.ModelAdmin):
    list_display = ('slug', 'name_en', 'name_ar', 'created_on')
    list_filter = ()
    search_fields = ['slug', 'name_en', 'name_ar']
    prepopulated_fields = {'slug': ('name_en',)}


admin.site.register(Included, IncludedAdmin)


class TripIncludedInline(NestedTabularInline):
    model = TripIncluded
    extra = 1


class TripNotIncludedInline(NestedTabularInline):
    model = TripNotIncluded
    extra = 1


class TripHotelRateInline(NestedTabularInline):
    model = TripHotelRate
    extra = 0


class TripHotelInlineFormset(forms.models.BaseInlineFormSet):
    def clean(self):
        try:
            merge = self.data.get('merge', '0')
            if merge == '1':
                hotels_count = len(self.forms)
                counts = dict()
                for index in range(hotels_count):
                    if self.forms[index].cleaned_data:
                        categories_count = len(self.forms[index].cleaned_data['categories'].all())
                        if categories_count > 1:
                            raise ValidationError(message="")

                        nights_count = len(self.forms[index].cleaned_data['nights'].all())
                        if nights_count > 1:
                            raise ValidationError(message="")

                        categories = self.forms[index].cleaned_data['categories'].all()
                        if len(categories) > 0:
                            hotel = self.forms[index].cleaned_data['hotel']
                            key = "{}_{}".format(categories[0].slug, hotel.slug)
                            if counts.get(key) is None:
                                counts[key] = 1
                            else:
                                raise ValidationError(message="")
        except Exception as e:
            msg = "For merged trips, you can only select single values for categories and nights for each hotel, with no duplicate categories per hotel"
            raise ValidationError(msg)


class TripHotelForm(forms.ModelForm):
    country = ModelChoiceField(queryset=Country.objects.all())
    city = ModelChoiceField(queryset=City.objects.all())

    def __init__(self, *args, **kwargs):
        super(TripHotelForm, self).__init__(*args, **kwargs)

        country_list = [('', '---------')] + [(i.id, i.__str__()) for i in Country.objects.all()]
        try:
            self.initial['country'] = kwargs['instance'].hotel.area.city.country.id
        except:
            pass

        try:
            self.initial['city'] = kwargs['instance'].hotel.area.city.id
            city_init_form = [('', '---------')] + [(i.id, i.__str__()) for i in City.objects.filter(
                country=kwargs['instance'].hotel.area.city.country.id
            )]
        except:
            city_init_form = [('', '---------')]

        try:
            hotel_list = [('', '---------')] + [(i.id, i.__str__()) for i in
                                                Hotel.objects.filter(area__city_id=self.instance.hotel.area.city).all()]
        except:
            hotel_list = [('', '---------')]

        try:
            category_list = [(i.id, i.__str__()) for i in
                             RoomCategory.objects.filter(room__hotel=int(kwargs['instance'].hotel.id)).distinct()]
        except:
            category_list = []

        try:
            type_list = [(i.id, i.__str__()) for i in
                         RoomType.objects.filter(room__hotel=int(kwargs['instance'].hotel.id)).distinct()]
        except:
            type_list = []

        self.fields['country'].widget = forms.Select(
            attrs={
                'onchange': 'getCity(this.id, this.value)',
                'style': 'width:100px'
            },
            choices=country_list,
        )
        self.fields['city'].widget = forms.Select(
            attrs={
                'onchange': 'getHotel(this.id, this.value)',
                'style': 'width:100px'
            },
            choices=city_init_form
        )

        self.fields['hotel'].widget = forms.Select(
            attrs={
                'onchange': 'getCategoriesAndTypes(this.id, this.value)',
                'style': 'width:300px',
            },
            choices=hotel_list,
        )

        self.fields['categories'].widget = forms.SelectMultiple(
            attrs={
                'onchange': '',
                'style': 'width:100px',
            },
            choices=category_list,
        )

        self.fields['types'].widget = forms.SelectMultiple(
            attrs={
                'onchange': '',
                'style': 'width:100px',
            },
            choices=type_list,
        )

    class Meta:
        model = Place
        exclude = []


class TripHotelInline(NestedTabularInline):
    formset = TripHotelInlineFormset
    form = TripHotelForm
    model = TripHotel
    extra = 0
    readonly_fields = ['ordering']

    def get_fields(self, request, obj=None, **kwargs):
        fields = super().get_fields(request, obj)
        fields.remove('city')
        fields.insert(fields.index('hotel'), 'city')

        fields.remove('country')
        fields.insert(fields.index('city'), 'country')

        return fields


class TripHotelGroupInline(NestedTabularInline):
    model = TripHotelGroup
    extra = 0
    inlines = [
        TripHotelInline,
    ]
    list_filter = ("hotel__area__city",)
    readonly_fields = ['ordering']


class TripAdmin(DynamicRawIDMixin, NestedModelAdmin):
    list_display = ('slug', 'title_en', 'title_ar', 'status', 'created_on')
    list_filter = ("status",)
    search_fields = ['slug', 'title_en', 'title_ar']
    prepopulated_fields = {'slug': ('title_en',)}
    dynamic_raw_id_fields = ('destinations'),
    inlines = [
        TripIncludedInline,
        TripNotIncludedInline,
        TripHotelGroupInline,
        TripHotelRateInline,
    ]

    def response_change(self, request, obj):
        if "_download_en" in request.POST:
            slug = request.POST.get('slug', None)
            if slug:
                trip = Trip.objects.get(slug=slug)

                days_count = len(trip.destinations.all())
                days = list()
                for i in range(days_count + 1):
                    days.append("Day {}".format(i))

                if trip:
                    rooms, room_types = self.get_hotels_list(trip)
                    data = {
                        'filename': trip.slug + '-en',
                        'trip': trip,
                        'days_en': days,
                        'room_types': room_types,
                        'rooms': rooms
                    }
                    response = html_to_pdf('trip/pdf/trip_en.html', data)
                    if response:
                        return response
            self.message_user(request, "Something went wrong!", level=messages.ERROR)
            return HttpResponseRedirect(".")
        elif "_download_en_docx" in request.POST:
            slug = request.POST.get('slug', None)
            if slug:
                trip = Trip.objects.get(slug=slug)

                days_count = len(trip.destinations.all())
                days = list()
                for i in range(days_count + 1):
                    days.append("Day {}".format(i))

                if trip:
                    rooms, room_types = self.get_hotels_list(trip)
                    data = {
                        'filename': trip.slug + '-en',
                        'trip': trip,
                        'days_en': days,
                        'room_types': room_types,
                        'rooms': rooms
                    }
                    response = html_to_docx('trip/pdf/trip_en.html', data)
                    if response:
                        return response
            self.message_user(request, "Something went wrong!", level=messages.ERROR)
            return HttpResponseRedirect(".")
        elif "_download_ar" in request.POST:
            slug = request.POST.get('slug', None)
            if slug:
                trip = Trip.objects.get(slug=slug)

                days_count = len(trip.destinations.all())
                days = list()
                for i in range(days_count + 1):
                    days.append("اليوم {}".format(i))

                if trip:
                    rooms, room_types = self.get_hotels_list(trip)
                    data = {
                        'filename': trip.slug + '-ar',
                        'trip': trip,
                        'days_ar': days,
                        'room_types': room_types,
                        'rooms': rooms
                    }
                    response = html_to_pdf('trip/pdf/trip_ar.html', data)
                    if response:
                        return response
            self.message_user(request, "Something went wrong!")
            return HttpResponseRedirect(".")
        elif "_download_ar_docx" in request.POST:
            slug = request.POST.get('slug', None)
            if slug:
                trip = Trip.objects.get(slug=slug)

                days_count = len(trip.destinations.all())
                days = list()
                for i in range(days_count + 1):
                    days.append("اليوم {}".format(i))

                if trip:
                    rooms, room_types = self.get_hotels_list(trip)
                    data = {
                        'filename': trip.slug + '-ar',
                        'trip': trip,
                        'days_ar': days,
                        'room_types': room_types,
                        'rooms': rooms
                    }
                    response = html_to_docx('trip/pdf/trip_ar.html', data)
                    if response:
                        return response
            self.message_user(request, "Something went wrong!")
            return HttpResponseRedirect(".")
        return super().response_change(request, obj)

    def get_hotels_list(self, trip):
        return trip.get_trip_table()

    class Media:
        js = (
            "//ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
            "js/chained-trip-area.js"
        )


admin.site.register(Trip, TripAdmin)
