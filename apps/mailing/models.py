import random
import string

from ckeditor_uploader.fields import RichTextUploadingField
from django.db import models
from sendgrid import SendGridAPIClient, Mail
from sortedm2m.fields import SortedManyToManyField

from apps.crown.utils import EmailUtils
from core import settings

STATUS_ACTIVE = (
    (0, "DISABLED"),
    (1, "ACTIVE"),
)


class MailingUser(models.Model):
    name = models.CharField(unique=True, max_length=50)
    email = models.CharField(unique=True, max_length=50)
    status = models.IntegerField(choices=STATUS_ACTIVE, default=1)

    def __str__(self):
        return '%s | %s' % (self.name, self.email)


class MailingGroup(models.Model):
    name = models.CharField(unique=True, max_length=50)
    status = models.IntegerField(choices=STATUS_ACTIVE, default=1)

    users = SortedManyToManyField(MailingUser, null=True, blank=True)

    def __str__(self):
        return self.name


class Email(models.Model):
    name = models.CharField(unique=True, max_length=50)
    subject = models.CharField(max_length=200)
    content = RichTextUploadingField(blank=False)

    slug = models.SlugField(max_length=200, unique=True, default="")

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    groups = SortedManyToManyField(MailingGroup, null=True, blank=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return '%s' % self.subject

    def send(self, request):
        for group in self.groups.filter(status=1):
            subscribers = group.users
            for sub in subscribers.filter(status=1):
                EmailUtils.send_subscription_email_newsletter(sub.email, self.subject, self.content)
