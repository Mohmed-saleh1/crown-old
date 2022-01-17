from django.db import models


# Create your models here.
class SubscribedUser(models.Model):
    email = models.CharField(unique=True, max_length=50)
