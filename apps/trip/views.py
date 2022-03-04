from django.views import generic
from apps.trip.models import Trip, TripType, Country, City, Place, Destination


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
        return context


class CountryDetails(generic.DetailView):
    model = Country
    template_name = 'trip/country.html'

    def get_context_data(self, **kwargs):
        context = super(CountryDetails, self).get_context_data(**kwargs)
        context['cities'] = City.objects.filter(status=1, country=context.get('country')).all()

        context['trips'] = Trip.objects.filter(status=1,
                                               destinations__place__city__country=context.get('country')).order_by(
            '-created_on').distinct().all()[:4]
        return context


class CityDetails(generic.DetailView):
    model = City
    template_name = 'trip/city.html'

    def get_context_data(self, **kwargs):
        context = super(CityDetails, self).get_context_data(**kwargs)
        context['places'] = Place.objects.filter(status=1, city=context.get('city')).all()
        context['trips'] = Trip.objects.filter(status=1,
                                               destinations__place__city=context.get('city')).order_by(
            '-created_on').distinct().all()[:4]
        return context


class PlaceDetails(generic.DetailView):
    model = Place
    template_name = 'trip/place.html'

    def get_context_data(self, **kwargs):
        context = super(PlaceDetails, self).get_context_data(**kwargs)
        context['trips'] = Trip.objects.filter(status=1,
                                               destinations__place=context.get('place')).order_by(
            '-created_on').distinct().all()[:4]
        return context
