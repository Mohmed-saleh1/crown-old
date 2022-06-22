import datetime

from django.db import models
from django.db.models import Q
from phonenumber_field.modelfields import PhoneNumberField

from apps.blog.utils_image import validate_image

STATUS_ENABLED = (
    (0, "Disabled"),
    (1, "Enabled")
)

STATUS_RESERVATION = (
    (0, 'PENDING'),
    (1, "CONFIRMED"),
)

Title = (
    (0, "Mr"),
    (1, "Mrs"),
    (2, "Ms"),
    (3, "Miss"),
    (4, 'Infant'),
    (5, 'Child')
)

CLASS = (
    (0, "Economy"),
    (1, "Business"),
)


class Airport(models.Model):
    name_en = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200)

    code = models.SlugField(max_length=200, unique=True)

    city = models.ForeignKey('trip.City', on_delete=models.CASCADE)

    status = models.IntegerField(choices=STATUS_ENABLED, default=1)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name_en']

    def __str__(self):
        return self.code


# Create your models here.
class Airline(models.Model):
    name_en = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200)

    code = models.SlugField(max_length=200, unique=True)

    thumbnail = models.ImageField(upload_to='media/uploads/images', blank=True, null=False, validators=[validate_image])

    status = models.IntegerField(choices=STATUS_ENABLED, default=1)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name_en']

    def __str__(self):
        return self.code


class Flight(models.Model):
    code = models.CharField(max_length=250)

    airline = models.ForeignKey(Airline, on_delete=models.CASCADE)

    from_airport = models.ForeignKey(Airport, on_delete=models.CASCADE, related_name="From_Airport")
    to_airport = models.ForeignKey(Airport, on_delete=models.CASCADE, related_name="To_Airport")

    departure_date = models.DateTimeField()
    arrival_date = models.DateTimeField()

    seats = models.IntegerField(default=0)

    status = models.IntegerField(choices=STATUS_ENABLED, default=1)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    def available(self):
        groups = ReservationGroup.objects.filter((Q(flight_departure=self) | Q(flight_return=self)))

        reserved = Reservation.objects.filter(group__in=groups).exclude(title=4).count()
        return self.seats - reserved

    def departure_d(self):
        return self.departure_date.strftime("%Y-%m-%d")

    def active(self):
        return self.departure_date >= datetime.datetime.now()

    class Meta:
        ordering = ['departure_date']

    def __str__(self):
        return "{} ( {} >>> {} )".format(self.code, self.from_airport.code, self.to_airport.code)


class ReservationGroup(models.Model):
    flight_departure = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name='flight_departure')
    flight_return = models.ForeignKey(Flight, on_delete=models.CASCADE , related_name='flight_return', blank=True, null=True)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    def reservation_name(self):
        reservation = Reservation.objects.filter(group=self).first()
        if reservation:
            return reservation.get_full_name()
        else:
            return ""

    def infants(self):
        return str(Reservation.objects.filter(group=self, title=4).count())

    def persons(self):
        return Reservation.objects.filter(group=self).exclude(title=4).count()

    def __str__(self):
        return str(f"{self.reservation_name()} . {self.flight_departure} ")

    class Meta:
        ordering = ['-created_on']
        verbose_name = "Reservation"
        verbose_name_plural = "Reservations"


class Reservation(models.Model):
    group = models.ForeignKey(ReservationGroup, on_delete=models.CASCADE)

    title = models.IntegerField(choices=Title, default=0)

    first_name = models.CharField(max_length=250)
    middle_name = models.CharField(max_length=250)
    last_name = models.CharField(max_length=250)

    inv_num = models.CharField(max_length=250, blank=True)
    passport_num = models.CharField(max_length=250)

    date_of_birth = models.DateField()

    phone = PhoneNumberField(max_length=250)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(f"{Title[self.title][1]}. {self.first_name} {self.last_name}")

    def get_full_name(self):
        return "{} {}".format(self.first_name, self.last_name)

    def get_title_str(self):
        return Title[self.title][1]

    class Meta:
        ordering = ['-created_on']
        verbose_name = "Record"
        verbose_name_plural = "Records"
