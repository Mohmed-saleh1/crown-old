from django.contrib import admin
from django.http import HttpResponseRedirect

from apps.hotel.models import RoomType
from apps.trip.models import Country, City, Place, Destination, Trip, TripType, TripHotel, TripRoom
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


class TripHotelInline(admin.StackedInline):
    model = TripHotel

class TripRoomInline(admin.StackedInline):
    model = TripRoom

class TripAdmin(admin.ModelAdmin):
    list_display = ('slug', 'title_en', 'title_ar', 'status', 'created_on')
    list_filter = ("status",)
    search_fields = ['slug', 'title_en', 'title_ar']
    prepopulated_fields = {'slug': ('title_en',)}
    aw_id_fields = ('destinations', )
    inlines = [
        TripHotelInline,
        TripRoomInline,
    ]

    def get_inline_instances(self, request, obj=None):
        fields = super(TripAdmin, self).get_inline_instances(request, obj)
        if obj is None:
            remove = TripRoomInline
        else:
            remove = TripHotelInline

        edited_fields = list()
        for field in fields:
            if type(field) != remove:
                edited_fields.append(field)
        return edited_fields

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
                                    'Day 9', 'Day 10'],
                        'room_types': RoomType.objects.filter(status=1).all(),
                        'rooms': self.get_hotels_list(trip)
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
                                    'اليوم ٧', 'اليوم ٨', 'اليوم ٩', 'اليوم ١٠', ],
                        'room_types': RoomType.objects.filter(status=1).all(),
                        'rooms': self.get_hotels_list(trip)
                    }
                    response = html_to_pdf('trip/pdf/trip_ar.html', data)
                    if response:
                        return response
            self.message_user(request, "Something went wrong!")
            return HttpResponseRedirect(".")
        return super().response_change(request, obj)

    def get_hotels_list(self, trip):
        rooms = TripRoom.objects.filter(trip=trip).order_by('room__hotel__city').all()

        city = dict()

        rooms_data = dict()
        for room in rooms:
            hotel_slug = room.room.hotel.slug
            room_type_slug = room.room.type.slug
            if hotel_slug not in rooms_data:
                data = dict()

                data['city_en'] = room.room.hotel.city.name_en
                if data['city_en'] not in city:
                    city[data['city_en']] = 1
                else:
                    city[data['city_en']] = city[data['city_en']] + 1

                data['city_ar'] = room.room.hotel.city.name_ar
                data['hotel_en'] = room.room.hotel.name_en
                data['hotel_ar'] = room.room.hotel.name_ar
                data['nights'] = room.nights
                data['flight_ticket_price'] = room.flight_ticket_price
                data['tour_price'] = room.tour_price
                data['pro_price'] = room.pro_price
                data['total'] = room.nights + room.flight_ticket_price + room.tour_price + room.pro_price
                data[
                    room_type_slug] = room.price / room.room.type.persons if room.room.type.persons > 0 else room.price
                data[room_type_slug] = (data[
                                            room_type_slug] * room.nights) + data['total']
                rooms_data[hotel_slug] = data
            else:
                data = rooms_data[hotel_slug]
                data[
                    room_type_slug] = room.price / room.room.type.persons if room.room.type.persons > 0 else room.price
                data[room_type_slug] = (data[
                                            room_type_slug] * room.nights) + data['total']

        rooms_data = list(rooms_data.values())
        for index in range(len(rooms_data)):
            rooms_data[index]['span'] = city[rooms_data[index]['city_en']]
            city[rooms_data[index]['city_en']] = 0

        return rooms_data


admin.site.register(Trip, TripAdmin)
