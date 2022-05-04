from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

STATUS_PUBLISH = (
    (0, "Disabled"),
    (1, "Enabled")
)

STATUS_SHOW = (
    (0, "Hide"),
    (1, "Show")
)


class HotelRate(models.Model):
    rate = models.FloatField(default=5, validators=[MinValueValidator(0)])
    profit = models.FloatField()

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['rate']

    def __str__(self):
        return '{}*'.format(int(self.rate) if self.rate.is_integer() else self.rate)


class Meal(models.Model):
    name_en = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200)

    slug = models.SlugField(max_length=200, unique=True)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return '%s | %s' % (self.name_en, self.name_ar)


class Hotel(models.Model):
    name_en = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200)

    slug = models.SlugField(max_length=200, unique=True)

    area = models.ForeignKey('trip.Area', on_delete=models.CASCADE)

    rate = models.ForeignKey(HotelRate, on_delete=models.CASCADE)

    transfer_per_person = models.FloatField(default=0)

    meals = models.ManyToManyField(Meal, blank=True, )

    status = models.IntegerField(choices=STATUS_PUBLISH, default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['area__city__country__name_en', 'area__city__name_en']

    def __str__(self):
        return '%s | %s' % (self.name_en, self.name_ar)


class RoomType(models.Model):
    name_en = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200)

    slug = models.SlugField(max_length=200, unique=True)

    persons = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['persons']

    def __str__(self):
        return '%s | %s' % (self.name_en, self.name_ar)


class RoomCategory(models.Model):
    name_en = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200)

    slug = models.SlugField(max_length=200, unique=True)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name_en']

    def __str__(self):
        return '%s | %s' % (self.name_en, self.name_ar)


class Room(models.Model):
    category = models.ForeignKey(RoomCategory, on_delete=models.CASCADE)
    type = models.ForeignKey(RoomType, on_delete=models.CASCADE)

    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE)

    price = models.FloatField()

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return '%s | %s : %s | %s' % (
            self.type.name_en, self.type.name_ar, self.category.name_en, self.category.name_ar)


class Night(models.Model):
    nights = models.PositiveIntegerField(unique=True, default=1,
                                         validators=[MinValueValidator(1), MaxValueValidator(12)])

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['nights']

    def __str__(self):
        return "{} nights".format(self.nights)
