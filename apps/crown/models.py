import random
import string

from ckeditor_uploader.fields import RichTextUploadingField
from django.db import models
from sendgrid import SendGridAPIClient, Mail

from apps.crown.utils import EmailUtils
from core import settings

STATUS_ACTIVE = (
    (0, "DISABLED"),
    (1, "ACTIVE"),
)


# Create your models here.
class SubscribedUser(models.Model):
    email = models.CharField(unique=True, max_length=50)
    status = models.IntegerField(choices=STATUS_ACTIVE, default=1)


# Create your models here.
class Newsletter(models.Model):
    subject = models.CharField(max_length=200)
    content = RichTextUploadingField(blank=False)

    slug = models.SlugField(max_length=200, unique=True, default="")

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return '%s' % self.subject

    def send(self, request):
        subscribers = SubscribedUser.objects.filter(status=1)
        for sub in subscribers:
            EmailUtils.send_subscription_email_newsletter(sub.email, self.subject, self.content)
