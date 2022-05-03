from clever_selects.views import ChainedSelectChoicesView
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.views import generic

from apps.hotel.models import RoomCategory, Hotel
from apps.trip.models import Trip, TripType, Country, City, Place, Area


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

        trip = context.get('trip')
        days_count = len(trip.destinations.all())
        days_en = list()
        days_ar = list()
        for i in range(days_count + 1):
            days_en.append("Day {}".format(i))
            days_ar.append("اليوم {}".format(i))

        context['days_ar'] = days_ar
        context['days_en'] = days_en
        context['rooms'], context['room_types'] = self.get_hotels_list()
        return context

    def get_hotels_list(self, **kwargs):
        context = super(TripDetail, self).get_context_data(**kwargs)
        trip = context.get('trip')
        return trip.get_trip_table()


class CountryDetails(generic.DetailView):
    model = Country
    template_name = 'trip/country.html'

    def get_context_data(self, **kwargs):
        context = super(CountryDetails, self).get_context_data(**kwargs)

        sort_index = 'name_ar' if self.request.LANGUAGE_CODE == 'ar' else 'name_en'
        context['cities'] = City.objects.filter(status=1, country=context.get('country')).order_by(sort_index).all()
        context['trips'] = Trip.objects.filter(Q(status=1) & (
                Q(trip_group__hotels__in=Hotel.objects.filter(area__city__country=context.get('country'))) | Q(
            destinations__place__city__country=context.get('country'), destinations__status=1))).order_by(
            '-created_on').distinct().all()[:4]
        return context


class CityDetails(generic.DetailView):
    model = City
    template_name = 'trip/city.html'

    def get_context_data(self, **kwargs):
        context = super(CityDetails, self).get_context_data(**kwargs)
        sort_index = 'name_ar' if self.request.LANGUAGE_CODE == 'ar' else 'name_en'
        context['places'] = Place.objects.filter(status=1, city=context.get('city')).order_by(sort_index).all()
        context['trips'] = Trip.objects.filter(Q(status=1) & (
                Q(trip_group__hotels__in=Hotel.objects.filter(area__city=context.get('city'))) | Q(
            destinations__place__city=context.get('city'), destinations__status=1))).order_by(
            '-created_on').distinct().all()[:4]
        return context


class PlaceDetails(generic.DetailView):
    model = Place
    template_name = 'trip/place.html'

    def get_context_data(self, **kwargs):
        context = super(PlaceDetails, self).get_context_data(**kwargs)
        sort_index = 'name_ar' if self.request.LANGUAGE_CODE == 'ar' else 'name_en'
        context['trips'] = Trip.objects.filter(status=1,
                                               destinations__place=context.get('place'),
                                               destinations__status=1).order_by(
            '-created_on').distinct().all()[:4]
        context['places'] = Place.objects.filter(status=1, city=context.get('place').city).order_by(sort_index).all()
        return context


class AjaxChainedView(ChainedSelectChoicesView):
    def get_child_set(self):
        parent_values = []
        if self.parent_value:
            parent_values = self.parent_value.split(",")

        if self.field == 'city' or self.field == 'cities':
            return City.objects.filter(country_id__in=parent_values)
        elif self.field == 'place':
            return Place.objects.filter(city_id__in=parent_values)
        elif self.field == 'area':
            return Area.objects.filter(city_id__in=parent_values)
        else:
            pass


@login_required
def cities_list(request, country_id):
    cities = City.objects.filter(country_id=int(country_id))
    return JsonResponse({'data': [{'id': c.id, 'name': c.__str__()} for c in cities]})


@login_required
def places_list(request, city_id):
    places = Place.objects.filter(city_id=int(city_id))
    return JsonResponse({'data': [{'id': p.id, 'name': p.__str__()} for p in places]})


@login_required
def areas_list(request, city_id):
    areas = Area.objects.filter(city_id=int(city_id))
    return JsonResponse({'data': [{'id': a.id, 'name': a.__str__()} for a in areas]})
