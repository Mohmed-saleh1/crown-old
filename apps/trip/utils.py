import math

from django.http import HttpResponse
from django.template import loader
from wkhtmltopdf import render_to_temporary_file, wkhtmltopdf

from apps.hotel.models import Room
from apps.trip.models import TripHotel, TripHotelGroup


def html_to_pdf(template, context=None):
    if context is None:
        context = {}

    template = loader.get_template(template)
    temp_file = render_to_temporary_file(template, context=context, dir="temp")

    pdf_output = wkhtmltopdf(pages=[temp_file.name], page_size='A4', margin_top='0in',
                             margin_right='0in',
                             margin_bottom='0in',
                             margin_left='0in')
    # try:
    #     pdf_output = wkhtmltopdf(pages=[temp_file.name], page_size='A4', margin_top='0in',
    #                              margin_right='0in',
    #                              margin_bottom='0in',
    #                              margin_left='0in')
    # except:
    #     pdf_output = None
    # finally:
    #     temp_file.close()

    if pdf_output:
        response = HttpResponse(pdf_output, content_type='application/pdf')
        response['Content-Disposition'] = "attachment; filename=" + context['filename'] + '.pdf'
        return response
    return None


def get_trip_table(trip):
    groups = TripHotelGroup.objects.filter(trip=trip).order_by('id').all()

    result = list()
    room_types = list()

    for group in groups:
        group_result, group_room_types = get_trip_group(trip, group)

        if group_result:
            result.append(group_result)

            for room_type in group_room_types:
                if room_type not in room_types:
                    room_types.append(room_type)

    return result, sorted(room_types, key=lambda d: d.persons)


def get_trip_group(trip, group):
    trip_hotels = TripHotel.objects.filter(group=group).order_by('hotel__area__city').all()

    room_types = []

    rooms_data = dict()
    for trip_hotel in trip_hotels:
        hotel = trip_hotel.hotel
        rooms = Room.objects.filter(hotel=hotel, category__in=trip_hotel.categories.all(),
                                    type__in=trip_hotel.types.all()).all()

        types = trip_hotel.types.all()
        for type in types:
            if type not in room_types:
                room_types.append(type)

        for room in rooms:
            city_slug = room.hotel.area.city.slug
            if city_slug not in rooms_data:
                rooms_data[city_slug] = dict()

            hotel_slug = room.hotel.slug
            if hotel_slug not in rooms_data[city_slug]:
                rooms_data[city_slug][hotel_slug] = dict()

            category_slug = room.category.slug
            if category_slug not in rooms_data[city_slug][hotel_slug]:
                rooms_data[city_slug][hotel_slug][category_slug] = dict()

            nights = trip_hotel.nights.all()
            for night in nights:
                night_slug = night.nights

                if night_slug not in rooms_data[city_slug][hotel_slug][category_slug]:
                    rooms_data[city_slug][hotel_slug][category_slug][night_slug] = dict()
                    data = dict()

                    data['city_en'] = room.hotel.area.city.name_en
                    data['city_ar'] = room.hotel.area.city.name_ar

                    data['hotel_en'] = room.hotel.name_en
                    data['hotel_ar'] = room.hotel.name_ar

                    data['area_en'] = room.hotel.area.name_en
                    data['area_ar'] = room.hotel.area.name_ar

                    data['rate'] = room.hotel.rate

                    data['meals_en'], data['meals_ar'] = get_hotel_meals(hotel)

                    data['category_en'] = room.category.name_en
                    data['category_ar'] = room.category.name_ar

                    data['nights'] = night.nights

                    data[
                        'total'] = trip.flight_ticket_price + trip.tour_price + trip.profit_price
                    data[
                        'hotel_profit'] = room.hotel.rate.profit
                else:
                    data = rooms_data[city_slug][hotel_slug][category_slug][night_slug]

                data[room.type.slug] = (room.price / room.type.persons) * night.nights

                rooms_data[city_slug][hotel_slug][category_slug][night.nights] = data

    room_types = sorted(room_types, key=lambda d: d.persons)
    result = reshape_trip_table(rooms_data, trip.merge, room_types)
    return result, room_types


def reshape_trip_table(rooms_data, merge, room_types):
    result = []

    group_data = {'group': rooms_data}
    room_span = get_span(group_data, 'group', 4)

    rooms_data_cities = list(rooms_data.keys())
    for city in rooms_data_cities:
        rooms_data_hotels = list(rooms_data[city].keys())
        city_span = get_span(rooms_data, city, 3)
        for hotel in rooms_data_hotels:
            rooms_data_categories = list(rooms_data[city][hotel].keys())
            hotel_span = get_span(rooms_data[city], hotel, 2)
            for category in rooms_data_categories:
                rooms_data_nights = list(rooms_data[city][hotel][category].keys())
                category_span = get_span(rooms_data[city][hotel], category, 1)

                for night in rooms_data_nights:
                    data = rooms_data[city][hotel][category][night]

                    data['city_span'] = city_span
                    if merge:
                        data['room_span'] = room_span
                        room_span = 0
                    else:
                        data['room_span'] = 1
                    city_span = 0

                    data['hotel_span'] = hotel_span
                    hotel_span = 0

                    data['category_span'] = category_span
                    category_span = 0

                    if merge:
                        for room_type in room_types:
                            city_total = get_total(group_data, 'group', 4, room_type)
                            data[room_type.slug] = city_total + get_profit(group_data, 'group', 4) + data['total']
                            data[room_type.slug] = math.ceil(data[room_type.slug])

                    else:
                        for room_type in room_types:
                            if room_type.slug in data:
                                data[room_type.slug] = data[room_type.slug] + data['total'] + data['hotel_profit']
                                data[room_type.slug] = math.ceil(data[room_type.slug])
                    result.append(data)

    return result


def get_hotel_meals(hotel):
    meals = hotel.meals.all()

    meals_string_en = ''
    meals_string_ar = ''
    for meal in meals:
        meals_string_en = meals_string_en + meal.name_en + '<br>'
        meals_string_ar = meals_string_ar + meal.name_ar + '<br>'

    if not meals_string_en:
        meals_string_en = '-'

    if not meals_string_ar:
        meals_string_ar = '-'

    return meals_string_en, meals_string_ar


def get_span(data, key, level):
    if level > 0:
        subs = list(data[key].keys())

        span = 0
        for sub in subs:
            span = span + get_span(data[key], sub, level - 1)

        return span
    else:
        return 1


def get_profit(data, key, level):
    room_data = data[key]
    if level > 0:
        max_profit = 0

        subs = list(data[key].keys())
        for sub in subs:
            max_profit_of_level = get_profit(data[key], sub, level - 1)
            if max_profit_of_level > max_profit:
                max_profit = max_profit_of_level

        return max_profit
    else:
        return room_data['hotel_profit']


def get_total(data, key, level, room_type):
    room_data = data[key]
    if level > 0:
        total = 0

        subs = list(data[key].keys())
        for sub in subs:
            total = total + get_total(data[key], sub, level - 1, room_type)

        return total
    else:
        rooms_total = 0
        if room_type.slug in room_data:
            rooms_total = rooms_total + room_data[room_type.slug]

        return rooms_total
