from .models import TripType, Country


def tripContext(request):
    tripTypes = TripType.objects.filter(status=1).order_by('-created_on').all()
    countries = Country.objects.filter(status=1).order_by('-created_on').all()
    return {
        'tripTypes': tripTypes,
        'countries': countries
    }
