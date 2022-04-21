from clever_selects.form_fields import ChainedModelChoiceField, ChainedModelMultipleChoiceField
from django import forms
from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms import ModelChoiceField, ModelMultipleChoiceField
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy
from nested_admin.nested import NestedModelAdmin, NestedTabularInline

from apps.trip.models import Country, City, Place, Destination, Trip, TripHotel, TripIncluded, \
    TripNotIncluded, Included, TripType, TripHotelGroup, Area
from apps.trip.utils import html_to_pdf, get_trip_table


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


class AreaAdmin(admin.ModelAdmin):
    list_display = ('slug', 'name_en', 'name_ar', 'created_on')
    list_filter = ()
    search_fields = ['slug', 'name_en', 'name_ar']
    prepopulated_fields = {'slug': ('name_en',)}
    autocomplete_fields = ['city']


admin.site.register(Area, AreaAdmin)


class PlaceForm(forms.ModelForm):
    country = ModelChoiceField(queryset=Country.objects.all())
    city = ChainedModelChoiceField(model=City, parent_field='country', ajax_url=reverse_lazy('ajax_chained_view'))

    def __init__(self, *args, **kwargs):
        instance = kwargs.get('instance', None)
        if instance and instance.city and instance.city.country:
            kwargs.update({
                "initial": {'country': instance.city.country.id, 'city': instance.city.id}
            })
        super(PlaceForm, self).__init__(*args, **kwargs)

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

    def get_fields(self, request, obj=None, **kwargs):
        fields = super().get_fields(request, obj)
        fields.remove('country')
        fields.insert(fields.index('city'), 'country')

        return fields

    class Media:
        js = (
            "//ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
        )


admin.site.register(Place, PlaceAdmin)


class DestinationForm(forms.ModelForm):
    country = ModelChoiceField(queryset=Country.objects.all())
    city = ChainedModelChoiceField(model=City, parent_field='country', ajax_url=reverse_lazy('ajax_chained_view'))
    place = ChainedModelChoiceField(model=Place, parent_field='city', ajax_url=reverse_lazy('ajax_chained_view'))

    def __init__(self, *args, **kwargs):
        instance = kwargs.get('instance', None)
        if instance and instance.place and instance.place.city and instance.place.city.country:
            kwargs.update({
                "initial": {'place': instance.place.id, 'city': instance.place.city.id,
                            'country': instance.place.city.country.id}
            })
        super(DestinationForm, self).__init__(*args, **kwargs)

    class Meta:
        model = Destination
        exclude = []


class DestinationAdmin(admin.ModelAdmin):
    form = DestinationForm
    list_display = ('slug', 'title_en', 'title_ar', 'created_on')
    list_filter = ()
    search_fields = ['slug', 'title_en', 'title_ar']
    prepopulated_fields = {'slug': ('title_en',)}
    autocomplete_fields = ['place']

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
    list_display = ('country',)
    list_filter = ('country',)


class TripNotIncludedInline(NestedTabularInline):
    model = TripNotIncluded
    extra = 1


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


class TripHotelInline(NestedTabularInline):
    formset = TripHotelInlineFormset
    model = TripHotel
    extra = 0
    autocomplete_fields = ['hotel']
    readonly_fields = ['ordering']

class TripHotelGroupInline(NestedTabularInline):
    model = TripHotelGroup
    extra = 0
    inlines = [
        TripHotelInline,
    ]
    list_filter = ("hotel__area__city",)
    readonly_fields = ['ordering']


class TripAdmin(NestedModelAdmin):
    list_display = ('slug', 'title_en', 'title_ar', 'status', 'created_on')
    list_filter = ("status",)
    search_fields = ['slug', 'title_en', 'title_ar']
    prepopulated_fields = {'slug': ('title_en',)}
    inlines = [
        TripIncludedInline,
        TripNotIncludedInline,
        TripHotelGroupInline,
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
            self.message_user(request, "Something went wrong!")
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
        return super().response_change(request, obj)

    def get_hotels_list(self, trip):
        return get_trip_table(trip)


admin.site.register(Trip, TripAdmin)
