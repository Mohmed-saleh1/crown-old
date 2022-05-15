import math

from ckeditor_uploader.fields import RichTextUploadingField
from django.db import models
from django.dispatch import receiver
from sortedm2m.fields import SortedManyToManyField

from apps.hotel.models import Room, Hotel, RoomType, RoomCategory, Night, Meal, HotelRate
from apps.trip.utils_image import validate_image

STATUS_PUBLISH = (
    (0, "Draft"),
    (1, "Publish")
)

STATUS_SHOW = (
    (0, "Hide"),
    (1, "Show")
)

STATUS_YES = (
    (0, "No"),
    (1, "Yes")
)


class Country(models.Model):
    name_en = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200)

    slug = models.SlugField(max_length=200, unique=True)
    thumbnail = models.ImageField(upload_to='media/uploads/images', blank=False, null=False,
                                  validators=[validate_image])

    description_en = models.TextField(blank=True)
    description_ar = models.TextField(blank=True)

    article_en = RichTextUploadingField(blank=True)
    article_ar = RichTextUploadingField(blank=True)

    status = models.IntegerField(choices=STATUS_PUBLISH, default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name_en']

    def __str__(self):
        return '%s | %s' % (self.name_en, self.name_ar)


class City(models.Model):
    name_en = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200)

    country = models.ForeignKey(Country, on_delete=models.CASCADE)

    slug = models.SlugField(max_length=200, unique=True)
    thumbnail = models.ImageField(upload_to='media/uploads/images', blank=False, null=False,
                                  validators=[validate_image])

    description_en = models.TextField(blank=True)
    description_ar = models.TextField(blank=True)

    article_en = RichTextUploadingField(blank=True)
    article_ar = RichTextUploadingField(blank=True)

    status = models.IntegerField(choices=STATUS_PUBLISH, default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name_en']

    def __str__(self):
        return '%s | %s' % (self.name_en, self.name_ar)


class Area(models.Model):
    name_en = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200)

    city = models.ForeignKey(City, on_delete=models.CASCADE)

    slug = models.SlugField(max_length=200, unique=True)

    status = models.IntegerField(choices=STATUS_PUBLISH, default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name_en']

    def __str__(self):
        return '%s | %s' % (self.name_en, self.name_ar)


class Place(models.Model):
    name_en = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200)

    city = models.ForeignKey(City, on_delete=models.CASCADE)

    slug = models.SlugField(max_length=200, unique=True)
    thumbnail = models.ImageField(upload_to='media/uploads/images', blank=True, null=False, validators=[validate_image])

    description_en = models.TextField(blank=True)
    description_ar = models.TextField(blank=True)

    article_en = RichTextUploadingField(blank=True)
    article_ar = RichTextUploadingField(blank=True)

    status = models.IntegerField(choices=STATUS_PUBLISH, default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name_en']

    def __str__(self):
        return '%s | %s' % (self.name_en, self.name_ar)


class Destination(models.Model):
    title_en = models.CharField(max_length=200)
    title_ar = models.CharField(max_length=200)

    place = models.ForeignKey(Place, on_delete=models.CASCADE)

    slug = models.SlugField(max_length=200, unique=True)
    thumbnail = models.ImageField(upload_to='media/uploads/images', blank=True, null=False, validators=[validate_image])

    description_en = models.TextField(blank=True)
    description_ar = models.TextField(blank=True)

    text_en = models.TextField(blank=True)
    text_ar = models.TextField(blank=True)

    optional = models.BooleanField(default=False)
    status = models.IntegerField(choices=STATUS_PUBLISH, default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['place__city__country__name_en', 'place__city__name_en']

    def __str__(self):
        return '%s|%s%s%s | %s%s' % (self.place.city.country.name_en,
                                     self.place.city.name_en,
                                     "-" * (40 - len(self.place.city.name_en) - len(self.place.city.country.name_en)),
                                     self.title_en,
                                     self.title_ar,
                                     " (optional | اختياري)" if self.optional else "")


class TripType(models.Model):
    name_en = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200)

    slug = models.SlugField(max_length=200, unique=True)

    thumbnail = models.ImageField(upload_to='media/uploads/images', blank=True, null=False, validators=[validate_image])

    description_en = models.TextField(blank=True)
    description_ar = models.TextField(blank=True)

    status = models.IntegerField(choices=STATUS_PUBLISH, default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name_en']

    def __str__(self):
        return '%s | %s' % (self.name_en, self.name_ar)

    def trips_count_en(self):
        return "{} Trips".format(Trip.objects.filter(type=self, status=1).count())

    def trips_count_ar(self):
        return "{} رحلات".format(TripType.en_to_ar_numb(Trip.objects.filter(type=self, status=1).count()))

    @staticmethod
    def en_to_ar_numb(number):
        number = str(number)
        dic = {
            '0': '۰',
            '1': '١',
            '2': '٢',
            '3': '۳',
            '4': '٤',
            '5': '۵',
            '6': '٦',
            '7': '۷',
            '8': '۸',
            '9': '۹',
            '.': ','
        }
        num = ""
        for n in number:
            num = num + dic.get(n)
        return num


class TripHotel(models.Model):
    group = models.ForeignKey('trip.TripHotelGroup', on_delete=models.CASCADE, related_name='hotel_group', default=1)
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE)

    categories = models.ManyToManyField(RoomCategory, blank=False, )
    types = models.ManyToManyField(RoomType, blank=False, )

    nights = models.ManyToManyField(Night, blank=False, )

    ordering = models.IntegerField(default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['ordering', 'hotel__name_en']

    def __str__(self):
        return self.hotel.__str__()

    def save(self, *args, **kwargs):
        try:
            super(TripHotel, self).save(*args, **kwargs)
        except:
            pass

    def compute_ordering(self):
        total_rooms_cost = 0
        count = 0
        for room in self.hotel.room_set.filter(type__in=self.types.all(), category__in=self.categories.all()).all():
            price_per_person = room.price / (1 if room.type.persons <= 0 else room.type.persons)
            total_rooms_cost = total_rooms_cost + price_per_person
            count = count + 1

        rates = self.group.trip.get_trip_rates()
        profit = self.hotel.rate.profit
        if rates and self.hotel.rate.rate in rates:
            profit = rates[self.hotel.rate.rate]

        if count > 0:
            total_rooms_cost = total_rooms_cost / count
            total_rooms_cost = total_rooms_cost + (
                    profit / total_rooms_cost) + self.hotel.transfer_per_person
            total_rooms_cost = math.ceil(total_rooms_cost)

        TripHotel.objects.filter(id=self.id).update(ordering=total_rooms_cost)
        return total_rooms_cost


class TripHotelGroup(models.Model):
    trip = models.ForeignKey('trip.Trip', on_delete=models.CASCADE, related_name='trip_group')
    hotels = models.ManyToManyField(Hotel, through=TripHotel, related_name='hotel_group', blank=True, )

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    ordering = models.IntegerField(default=0)

    class Meta:
        ordering = ['ordering', 'id']

    def __str__(self):
        return "Group {}".format(self.id)

    def save(self, *args, **kwargs):
        try:
            super(TripHotelGroup, self).save(*args, **kwargs)
        except:
            pass

    def compute_ordering(self):
        group_order = 0

        total_group_transfer = 0
        added = dict()

        for hotel in self.hotel_group.all():
            group_order = group_order + hotel.compute_ordering()

            if hotel.hotel.slug not in added:
                added[hotel.hotel.slug] = hotel.hotel.slug
                total_group_transfer = total_group_transfer + hotel.hotel.transfer_per_person

        group_order = math.ceil(group_order + total_group_transfer)

        self.ordering = group_order
        TripHotelGroup.objects.filter(id=self.id).update(ordering=group_order)
        return group_order

    def compute_ordering_lowest(self):
        group_order = 9999999
        for hotel in self.hotel_group.all():
            hotel_rate = hotel.compute_ordering()
            if hotel_rate < group_order:
                group_order = hotel_rate

        group_order = math.ceil(group_order)

        self.ordering = group_order
        TripHotelGroup.objects.filter(id=self.id).update(ordering=group_order)
        return group_order


class Included(models.Model):
    name_en = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200)

    slug = models.SlugField(max_length=200, unique=True)

    thumbnail_ar = models.ImageField(upload_to='media/uploads/images', blank=True, null=False,
                                     validators=[validate_image])
    thumbnail_en = models.ImageField(upload_to='media/uploads/images', blank=True, null=False,
                                     validators=[validate_image])

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name_en']

    def __str__(self):
        return '%s | %s' % (self.name_en, self.name_ar)


class TripHotelRate(models.Model):
    trip = models.ForeignKey('trip.Trip', on_delete=models.CASCADE, related_name='trip_hotel_rate')
    rate = models.ForeignKey(HotelRate, on_delete=models.CASCADE)
    profit = models.FloatField(default=0)

    def __str__(self):
        return self.rate.__str__()


class TripIncluded(models.Model):
    trip = models.ForeignKey('trip.Trip', on_delete=models.CASCADE, related_name='trip_included')
    includes = models.ForeignKey(Included, on_delete=models.CASCADE)

    def __str__(self):
        return self.includes.__str__()


class TripNotIncluded(models.Model):
    trip = models.ForeignKey('trip.Trip', on_delete=models.CASCADE, related_name='trip_not_included')
    not_includes = models.ForeignKey(Included, on_delete=models.CASCADE)

    def __str__(self):
        return self.not_includes.__str__()


class Trip(models.Model):
    title_en = models.CharField(max_length=200)
    title_ar = models.CharField(max_length=200)

    admin_note = models.TextField(blank=True)

    slug = models.SlugField(max_length=200, unique=True)

    type = models.ForeignKey(TripType, on_delete=models.CASCADE)

    thumbnail = models.ImageField(upload_to='media/uploads/images', blank=True, null=False, validators=[validate_image])

    description_en = models.TextField(blank=True)
    description_ar = models.TextField(blank=True)

    destinations = SortedManyToManyField(Destination, null=True, blank=True)

    profit_price = models.FloatField(default=0)
    tour_price = models.FloatField(default=0)
    flight_ticket_price = models.FloatField(default=0)

    included = models.ManyToManyField(Included, through=TripIncluded, related_name='trip_included', blank=True, )
    not_included = models.ManyToManyField(Included, through=TripNotIncluded, related_name='trip_not_included',
                                          blank=True, )

    hotels_rates = models.ManyToManyField(HotelRate, through=TripHotelRate, related_name='trip_hotel_rate',
                                          blank=True, )

    note_en = RichTextUploadingField(blank=True)
    note_ar = RichTextUploadingField(blank=True)

    status = models.IntegerField(choices=STATUS_PUBLISH, default=0)
    merge = models.IntegerField(choices=STATUS_YES, default=0)
    show_area = models.IntegerField(choices=STATUS_YES, default=1)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return '%s | %s' % (self.title_en, self.title_ar)

    def compute_ordering(self):
        if self.merge:
            for group in self.trip_group.all():
                group.compute_ordering()
        else:
            for group in self.trip_group.all():
                group.compute_ordering_lowest()

    def compute_price(self):
        rooms, types = self.get_trip_table()
        room_0 = rooms[0][0] if rooms and rooms[0] and rooms[0][0] else None

        lowest = 9999999
        if room_0:
            for type in types:
                if type.slug in rooms[0][0] and rooms[0][0][type.slug] and rooms[0][0][type.slug] < lowest:
                    lowest = rooms[0][0][type.slug]

        total = self.flight_ticket_price + self.tour_price + self.profit_price
        return total if lowest == 9999999 else lowest

    def price_en(self):
        return "{} JoD".format(self.compute_price())

    def price_ar(self):
        return "{} د.ا".format(Trip.en_to_ar_numb(self.compute_price()))

    @staticmethod
    def en_to_ar_numb(number):
        number = str(number)
        dic = {
            '0': '۰',
            '1': '١',
            '2': '٢',
            '3': '۳',
            '4': '٤',
            '5': '۵',
            '6': '٦',
            '7': '۷',
            '8': '۸',
            '9': '۹',
            '.': ','
        }

        num = ""
        for n in number:
            num = num + dic.get(n)
        return num

    def get_trip_rates(self):
        rates_data = dict()

        rates = self.trip_hotel_rate.all()
        for rate in rates:
            rates_data[rate.rate.rate] = rate.profit

        return rates_data

    def get_trip_table(self):
        groups = TripHotelGroup.objects.filter(trip=self).order_by('ordering', 'id').all()
        rates = self.get_trip_rates()

        result = list()
        room_types = list()

        if self.merge:
            for group in groups:
                group_result, group_room_types = self.get_trip_group(self, group, rates)

                if group_result:
                    result.append(group_result)

                    for room_type in group_room_types:
                        if room_type not in room_types:
                            room_types.append(room_type)
        else:
            for group in groups:
                hotels = TripHotel.objects.filter(group=group).order_by('ordering', 'hotel__name_en').all()
                for hotel in hotels:
                    group_result, group_room_types = self.get_trip_group(self, group, rates, hotel)

                    if group_result:
                        result.append(group_result)

                        for room_type in group_room_types:
                            if room_type not in room_types:
                                room_types.append(room_type)

        return result, sorted(room_types, key=lambda d: d.persons)

    def get_trip_group(self, trip, group, rates, hotel=None):
        if hotel:
            trip_hotels = TripHotel.objects.filter(group=group, id=hotel.id).order_by('ordering', 'hotel__name_en').all()
        else:
            trip_hotels = TripHotel.objects.filter(group=group).order_by('ordering', 'hotel__name_en').all()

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

                        data['hotel_slug'] = room.hotel.slug

                        data['area_en'] = room.hotel.area.name_en
                        data['area_ar'] = room.hotel.area.name_ar

                        data['rate'] = room.hotel.rate

                        data['meals_en'], data['meals_ar'] = self.get_hotel_meals(hotel)

                        data['category_en'] = room.category.name_en
                        data['category_ar'] = room.category.name_ar

                        data['nights'] = night.nights

                        data[
                            'total'] = trip.flight_ticket_price + trip.tour_price + trip.profit_price
                        data[
                            'hotel_profit'] = rates[
                            room.hotel.rate.rate] if room.hotel.rate.rate in rates else room.hotel.rate.profit
                        data[
                            'hotel_transfer'] = room.hotel.transfer_per_person
                    else:
                        data = rooms_data[city_slug][hotel_slug][category_slug][night_slug]

                    data[room.type.slug] = (room.price / room.type.persons) * night.nights

                    rooms_data[city_slug][hotel_slug][category_slug][night.nights] = data

        room_types = sorted(room_types, key=lambda d: d.persons)
        result = self.reshape_trip_table(rooms_data, trip.merge, room_types)
        return result, room_types

    def reshape_trip_table(self, rooms_data, merge, room_types):
        result = []

        group_data = {'group': rooms_data}
        room_span = self.get_span(group_data, 'group', 4)

        rooms_data_cities = list(rooms_data.keys())
        for city in rooms_data_cities:
            rooms_data_hotels = list(rooms_data[city].keys())
            city_span = self.get_span(rooms_data, city, 3)
            for hotel in rooms_data_hotels:
                rooms_data_categories = list(rooms_data[city][hotel].keys())
                hotel_span = self.get_span(rooms_data[city], hotel, 2)
                for category in rooms_data_categories:
                    rooms_data_nights = list(rooms_data[city][hotel][category].keys())
                    category_span = self.get_span(rooms_data[city][hotel], category, 1)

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
                                city_total = self.get_total(group_data, 'group', 4, room_type)
                                data[room_type.slug] = city_total + self.get_profit(group_data, 'group', 4) + data[
                                    'total'] + self.get_transfer_rate(group_data, 'group', 4)
                                data[room_type.slug] = math.ceil(data[room_type.slug])

                        else:
                            for room_type in room_types:
                                if room_type.slug in data:
                                    data[room_type.slug] = data[room_type.slug] + data['total'] + data['hotel_profit'] + \
                                                           data['hotel_transfer']
                                    data[room_type.slug] = math.ceil(data[room_type.slug])
                        result.append(data)

        return result

    def get_hotel_meals(self, hotel):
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

    def get_span(self, data, key, level):
        if level > 0:
            subs = list(data[key].keys())

            span = 0
            for sub in subs:
                span = span + self.get_span(data[key], sub, level - 1)

            return span
        else:
            return 1

    def get_profit(self, data, key, level):
        room_data = data[key]
        if level > 0:
            max_profit = 0

            subs = list(data[key].keys())
            for sub in subs:
                max_profit_of_level = self.get_profit(data[key], sub, level - 1)
                if max_profit_of_level > max_profit:
                    max_profit = max_profit_of_level

            return max_profit
        else:
            return room_data['hotel_profit']

    def get_level_transfer_rate(self, data, key, level):
        rates = dict()

        room_data = data[key]
        if level > 0:
            subs = list(data[key].keys())
            for sub in subs:
                level_rates = self.get_level_transfer_rate(data[key], sub, level - 1)
                if level_rates:
                    rates.update(level_rates)
            return rates
        else:
            return {
                room_data['hotel_slug']: room_data['hotel_transfer']
            }

    def get_transfer_rate(self, data, key, level):
        total_rate = 0

        rates = self.get_level_transfer_rate(data, key, level)
        hotels = list(rates.keys())
        for hotel in hotels:
            total_rate = total_rate + rates[hotel]

        return total_rate

    def get_total(self, data, key, level, room_type):
        room_data = data[key]
        if level > 0:
            total = 0

            subs = list(data[key].keys())
            for sub in subs:
                total = total + self.get_total(data[key], sub, level - 1, room_type)

            return total
        else:
            rooms_total = 0
            if room_type.slug in room_data:
                rooms_total = rooms_total + room_data[room_type.slug]

            return rooms_total


@receiver(models.signals.m2m_changed, sender=TripHotel.categories.through)
def compute_ordering_categories(sender, **kwargs):
    action = kwargs.pop('action', None)
    instance = kwargs.get('instance', None)
    if instance and action == "post_add":
        instance.group.trip.compute_ordering()


@receiver(models.signals.m2m_changed, sender=TripHotel.types.through)
def compute_ordering_group_types(sender, **kwargs):
    action = kwargs.pop('action', None)
    instance = kwargs.get('instance', None)
    if instance and action == "post_add":
        instance.group.trip.compute_ordering()


@receiver(models.signals.post_save, sender=TripHotel)
def compute_ordering_trip_hotel(sender, instance, created, **kwargs):
    instance.group.trip.compute_ordering()


@receiver(models.signals.post_delete, sender=TripHotel)
def compute_ordering_trip_hotel_delete(sender, instance, **kwargs):
    instance.group.trip.compute_ordering()


@receiver(models.signals.post_save, sender=Trip)
def compute_ordering_trip(sender, instance, created, **kwargs):
    instance.compute_ordering()


@receiver(models.signals.post_save, sender=Hotel)
def compute_ordering_hotel(sender, instance, created, **kwargs):
    hotels = TripHotel.objects.filter(hotel=instance).all()
    for hotel in hotels:
        hotel.save()
