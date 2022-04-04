from django.views import generic

from apps.hotel.models import RoomType
from apps.trip.models import Trip, TripType, Country, City, Place, Destination, TripRoom


class Trips(generic.DetailView):
    model = TripType
    template_name = 'trip/trips.html'

    def get_context_data(self, **kwargs):
        context = super(Trips, self).get_context_data(**kwargs)
        context['trips'] = Trip.objects.filter(status=1, type=context.get('triptype')).all()
        return context


class TripDetail(generic.DetailView):
    model = Trip
    template_name = 'trip/trip.html'

    def get_context_data(self, **kwargs):
        context = super(TripDetail, self).get_context_data(**kwargs)
        context['days_ar'] = ['اليوم ٠', 'اليوم ١', 'اليوم ٢', 'اليوم ٣', 'اليوم ٤', 'اليوم ٥', 'اليوم ٦', 'اليوم ٧',
                              'اليوم ٨', 'اليوم ٩', 'اليوم ١٠', ]
        context['days_en'] = ['Day 0', 'Day 1', 'Day 2', 'Day 3', 'Day 4', 'Day 5', 'Day 6', 'Day 7', 'Day 8', 'Day 9',
                              'Day 10']
        context['rooms'] = self.get_hotels_list()
        context['room_types'] = RoomType.objects.filter(status=1).all()
        return context

    def get_hotels_list(self, **kwargs):
        context = super(TripDetail, self).get_context_data(**kwargs)
        rooms = TripRoom.objects.filter(trip=context.get('trip')).order_by('room__hotel__city').all()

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


class CountryDetails(generic.DetailView):
    model = Country
    template_name = 'trip/country.html'

    def get_context_data(self, **kwargs):
        context = super(CountryDetails, self).get_context_data(**kwargs)
        context['cities'] = City.objects.filter(status=1, country=context.get('country')).all()

        context['trips'] = Trip.objects.filter(status=1,
                                               destinations__place__city__country=context.get('country'),
                                               destinations__status=1).order_by(
            '-created_on').distinct().all()[:4]
        return context


class CityDetails(generic.DetailView):
    model = City
    template_name = 'trip/city.html'

    def get_context_data(self, **kwargs):
        context = super(CityDetails, self).get_context_data(**kwargs)
        context['places'] = Place.objects.filter(status=1, city=context.get('city')).all()
        context['trips'] = Trip.objects.filter(status=1,
                                               destinations__place__city=context.get('city'),
                                               destinations__status=1).order_by(
            '-created_on').distinct().all()[:4]
        return context


class PlaceDetails(generic.DetailView):
    model = Place
    template_name = 'trip/place.html'

    def get_context_data(self, **kwargs):
        context = super(PlaceDetails, self).get_context_data(**kwargs)
        context['trips'] = Trip.objects.filter(status=1,
                                               destinations__place=context.get('place'),
                                               destinations__status=1).order_by(
            '-created_on').distinct().all()[:4]
        return context
