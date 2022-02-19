from django.contrib import admin
from django.template.defaulttags import url
from django.urls import reverse
from django.utils.html import format_html

from apps.trip.models import Country, City, Place, Destination, Trip, TripType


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

admin.site.register(Trip, TripAdmin)
