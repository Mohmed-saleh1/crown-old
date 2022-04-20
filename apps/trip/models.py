from ckeditor_uploader.fields import RichTextUploadingField
from django.db import models
from sortedm2m.fields import SortedManyToManyField

from apps.hotel.models import Room, Hotel, RoomType, RoomCategory, Night, Meal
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
        ordering = ['place__city__name_en']

    def __str__(self):
        return '%s|%s%s%s | %s%s' % (
            self.place.city.name_en, self.place.city.country.name_en,
            "-" * (40 - len(self.place.city.name_en) - len(self.place.city.country.name_en)), self.title_en,
            self.title_ar,
            " (optional | اختياري)" if self.optional else "")


class TripType(models.Model):
    name_en = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200)

    slug = models.SlugField(max_length=200, unique=True)

    description_en = models.TextField(blank=True)
    description_ar = models.TextField(blank=True)

    status = models.IntegerField(choices=STATUS_PUBLISH, default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name_en']

    def __str__(self):
        return '%s | %s' % (self.name_en, self.name_ar)


class TripHotel(models.Model):
    group = models.ForeignKey('trip.TripHotelGroup', on_delete=models.CASCADE, related_name='hotel_group', default=1)
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE)

    categories = models.ManyToManyField(RoomCategory, blank=True, )
    types = models.ManyToManyField(RoomType, blank=True, )

    nights = models.ManyToManyField(Night, blank=True, )

    rank = models.IntegerField(default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['rank']

    def __str__(self):
        return self.hotel.__str__()


class TripHotelGroup(models.Model):
    trip = models.ForeignKey('trip.Trip', on_delete=models.CASCADE, related_name='trip_group')
    hotels = models.ManyToManyField(Hotel, through=TripHotel, related_name='hotel_group', blank=True, )

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    rank = models.IntegerField(default=0)

    class Meta:
        ordering = ['rank']

    def __str__(self):
        return "Group {}".format(self.id)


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

    note_en = RichTextUploadingField(blank=True)
    note_ar = RichTextUploadingField(blank=True)

    status = models.IntegerField(choices=STATUS_PUBLISH, default=0)
    merge = models.IntegerField(choices=STATUS_YES, default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return '%s | %s' % (self.title_en, self.title_ar)
