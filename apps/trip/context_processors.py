from .models import TripType, Country


def tripContext(request):
    sort_index = 'name_ar' if request.LANGUAGE_CODE == 'ar' else 'name_en'
    tripTypes = TripType.objects.filter(status=1).order_by(sort_index).all()
    countries = Country.objects.filter(status=1).order_by(sort_index).all()
    return {
        'tripTypes': tripTypes,
        'countries': countries
    }
