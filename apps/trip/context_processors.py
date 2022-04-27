from .models import TripType, Country
from ..crown.utils import FacebookUtils


def tripContext(request):
    sort_index = 'name_ar' if request.LANGUAGE_CODE == 'ar' else 'name_en'
    tripTypes = TripType.objects.filter(status=1).order_by(sort_index).all()
    countries = Country.objects.filter(status=1).order_by(sort_index).all()
    facebook_ratings = FacebookUtils.get_facebook_ratings()
    return {
        'tripTypes': tripTypes,
        'countries': countries,
        'facebook_ratings': facebook_ratings
    }
