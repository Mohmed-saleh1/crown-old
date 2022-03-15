from ckeditor_uploader.fields import RichTextUploadingField
from django.db import models
from sortedm2m.fields import SortedManyToManyField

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
        ordering = ['-created_on']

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
        ordering = ['-created_on']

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
        ordering = ['-created_on']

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

    status = models.IntegerField(choices=STATUS, default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return '%s | %s' % (self.title_en, self.title_ar)
