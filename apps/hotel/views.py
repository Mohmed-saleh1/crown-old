from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render

# Create your views here.
from apps.hotel.models import RoomCategory, RoomType, Hotel


@login_required
def categories_list(request, hotel_id):
    categories = RoomCategory.objects.filter(room__hotel=int(hotel_id)).distinct()
    return JsonResponse({'data': [{'id': c.id, 'name': c.__str__()} for c in categories]})


@login_required
def types_list(request, hotel_id):
    types = RoomType.objects.filter(room__hotel=int(hotel_id)).distinct()
    return JsonResponse({'data': [{'id': t.id, 'name': t.__str__()} for t in types]})


@login_required
def hotels_list(request, city_id):
    hotels = Hotel.objects.filter(area__city_id=int(city_id)).distinct()
    return JsonResponse({'data': [{'id': h.id, 'name': h.__str__()} for h in hotels]})