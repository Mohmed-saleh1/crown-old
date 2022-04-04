from ckeditor_uploader.fields import RichTextUploadingField
from django.db import models
from sortedm2m.fields import SortedManyToManyField

from apps.hotel.models import Room, Hotel

STATUS = (
    (0, "Draft"),
    (1, "Publish")
)


class Country(models.Model):
    name_en = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200)

    slug = models.SlugField(max_length=200, unique=True)
    thumbnail = models.ImageField(upload_to='media/uploads/images', blank=False, null=False)

    description_en = models.TextField(blank=True)
    description_ar = models.TextField(blank=True)

    article_en = RichTextUploadingField(blank=True)
    article_ar = RichTextUploadingField(blank=True)

    status = models.IntegerField(choices=STATUS, default=0)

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
    thumbnail = models.ImageField(upload_to='media/uploads/images', blank=False, null=False)

    description_en = models.TextField(blank=True)
    description_ar = models.TextField(blank=True)

    article_en = RichTextUploadingField(blank=True)
    article_ar = RichTextUploadingField(blank=True)

    status = models.IntegerField(choices=STATUS, default=0)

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
    thumbnail = models.ImageField(upload_to='media/uploads/images', blank=True, null=False)

    description_en = models.TextField(blank=True)
    description_ar = models.TextField(blank=True)

    article_en = RichTextUploadingField(blank=True)
    article_ar = RichTextUploadingField(blank=True)

    status = models.IntegerField(choices=STATUS, default=0)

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
    thumbnail = models.ImageField(upload_to='media/uploads/images', blank=True, null=False)

    description_en = models.TextField(blank=True)
    description_ar = models.TextField(blank=True)

    text_en = models.TextField(blank=True)
    text_ar = models.TextField(blank=True)

    optional = models.BooleanField(default=False)
    status = models.IntegerField(choices=STATUS, default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return '%s | %s%s' % (self.title_en, self.title_ar, " (optional | اختياري)" if self.optional else "")


class TripType(models.Model):
    name_en = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200)

    slug = models.SlugField(max_length=200, unique=True)

    description_en = models.TextField(blank=True)
    description_ar = models.TextField(blank=True)

    status = models.IntegerField(choices=STATUS, default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return '%s | %s' % (self.name_en, self.name_ar)


class TripHotel(models.Model):
    trip = models.ForeignKey('trip.Trip', on_delete=models.CASCADE, related_name='trip_hotel')
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE)

    nights = models.IntegerField()

    pro_price = models.FloatField(default=0)
    tour_price = models.FloatField(default=0)
    flight_ticket_price = models.FloatField(default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return self.hotel.__str__()

    def save(self, *args, **kwargs):
        super(TripHotel, self).save(*args, **kwargs)

        rooms = Room.objects.filter(hotel_id=self.hotel_id)
        for room in rooms:
            TripRoom.objects.create(trip=self.trip, room=room, price=room.price, nights=self.nights, pro_price=self.pro_price, tour_price=self.tour_price, flight_ticket_price=self.flight_ticket_price)


class TripRoom(models.Model):
    trip = models.ForeignKey('trip.Trip', on_delete=models.CASCADE, related_name='trip_room')
    room = models.ForeignKey(Room, on_delete=models.CASCADE)

    price = models.FloatField()
    nights = models.IntegerField()

    pro_price = models.FloatField(default=0)
    tour_price = models.FloatField(default=0)
    flight_ticket_price = models.FloatField(default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return self.room.__str__()


class Trip(models.Model):
    title_en = models.CharField(max_length=200)
    title_ar = models.CharField(max_length=200)

    slug = models.SlugField(max_length=200, unique=True)

    type = models.ForeignKey(TripType, on_delete=models.CASCADE)

    thumbnail = models.ImageField(upload_to='media/uploads/images', blank=True, null=False)

    description_en = models.TextField(blank=True)
    description_ar = models.TextField(blank=True)

    extra_en = RichTextUploadingField(blank=True)
    extra_ar = RichTextUploadingField(blank=True)

    destinations = SortedManyToManyField(Destination)

    hotels = models.ManyToManyField(Hotel, through=TripHotel, related_name='trip_hotel',)
    rooms = models.ManyToManyField(Room, through=TripRoom, related_name='trip_room',)

    status = models.IntegerField(choices=STATUS, default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return '%s | %s' % (self.title_en, self.title_ar)
