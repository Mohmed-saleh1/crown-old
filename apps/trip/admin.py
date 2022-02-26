from django.contrib import admin
from django.http import HttpResponseRedirect
from django.template.defaulttags import url
from apps.trip.models import Country, City, Place, Destination, Trip, TripType
from apps.trip.utils import html_to_pdf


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


admin.site.register(City, CityAdmin)


class PlaceAdmin(admin.ModelAdmin):
    list_display = ('slug', 'name_en', 'name_ar', 'created_on')
    list_filter = ()
    search_fields = ['slug', 'name_en', 'name_ar']
    prepopulated_fields = {'slug': ('name_en',)}


admin.site.register(Place, PlaceAdmin)


class DestinationAdmin(admin.ModelAdmin):
    list_display = ('slug', 'title_en', 'title_ar', 'created_on')
    list_filter = ()
    search_fields = ['slug', 'title_en', 'title_ar']
    prepopulated_fields = {'slug': ('title_en',)}


admin.site.register(Destination, DestinationAdmin)


class TripTypeAdmin(admin.ModelAdmin):
    list_display = ('slug', 'name_en', 'name_ar', 'status', 'created_on')
    list_filter = ("status",)
    search_fields = ['slug', 'name_en', 'name_ar']
    prepopulated_fields = {'slug': ('name_en',)}


admin.site.register(TripType, TripTypeAdmin)


class TripAdmin(admin.ModelAdmin):
    list_display = ('slug', 'title_en', 'title_ar', 'status', 'created_on')
    list_filter = ("status",)
    search_fields = ['slug', 'title_en', 'title_ar']
    prepopulated_fields = {'slug': ('title_en',)}
    aw_id_fields = ('destinations',)

    def response_change(self, request, obj):
        if "_download_en" in request.POST:
            slug = request.POST.get('slug', None)
            if slug:
                trip = Trip.objects.get(slug=slug)
                if trip:
                    data = {
                        'filename': trip.slug + '-en',
                        'trip': trip,
                        'days_en': ['Day 0', 'Day 1', 'Day 2', 'Day 3', 'Day 4', 'Day 5', 'Day 6', 'Day 7', 'Day 8',
                                    'Day 9', 'Day 10']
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
                if trip:
                    data = {
                        'filename': trip.slug + '-ar',
                        'trip': trip,
                        'days_ar': ['اليوم ٠', 'اليوم ١', 'اليوم ٢', 'اليوم ٣', 'اليوم ٤', 'اليوم ٥', 'اليوم ٦',
                                    'اليوم ٧', 'اليوم ٨', 'اليوم ٩', 'اليوم ١٠', ]

                    }
                    response = html_to_pdf('trip/pdf/trip_ar.html', data)
                    if response:
                        return response
            self.message_user(request, "Something went wrong!")
            return HttpResponseRedirect(".")
        return super().response_change(request, obj)


admin.site.register(Trip, TripAdmin)
