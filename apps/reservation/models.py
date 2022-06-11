import datetime

import pytz as pytz
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField

STATUS_ENABLED = (
    (0, "Disabled"),
    (1, "Enabled")
)

STATUS_RESERVATION = (
    (1, "CONFIRMED"),
    (0, 'CANCELLED')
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
    return_date = models.DateTimeField()

    seats = models.IntegerField(default=0)

    status = models.IntegerField(choices=STATUS_ENABLED, default=1)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    def available(self):
        reserved = Reservation.objects.filter(flight=self, status=1).count()
        return self.seats - reserved

    def available_return(self):
        reserved = Reservation.objects.filter(flight=self, status=1, reserve_return=True).count()
        return self.seats - reserved

    def departure_d(self):
        return self.departure_date.strftime("%Y-%m-%d")

    def return_d(self):
        return self.return_date.strftime("%Y-%m-%d")

    def active(self):
        return self.departure_date >= datetime.datetime.now()

    class Meta:
        ordering = ['departure_date', 'return_date']

    def __str__(self):
        return self.code


class Reservation(models.Model):
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE)

    title = models.IntegerField(choices=Title, default=0)

    first_name = models.CharField(max_length=250)
    middle_name = models.CharField(max_length=250)
    last_name = models.CharField(max_length=250)

    inv_num = models.CharField(max_length=250)
    passport_num = models.CharField(max_length=250)

    date_of_birth = models.DateField()

    phone = PhoneNumberField(max_length=250)

    reserve_return = models.BooleanField(default=False)

    status = models.IntegerField(choices=STATUS_RESERVATION, default=1)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(f"{Title[self.title][1]}. {self.first_name} {self.last_name}")
