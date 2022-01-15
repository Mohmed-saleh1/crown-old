from django.db import models


# Create your models here.
class SubscribedUsers(models.Model):
    email = models.CharField(unique=True, max_length=50)
