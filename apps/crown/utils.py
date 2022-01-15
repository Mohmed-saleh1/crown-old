import facebook
from django.core.cache import cache
from django.core.mail import send_mail

import core.settings as settings


class FacebookUtils:
    @staticmethod
    def call_facebook_ratings_api():
        try:
            token = {settings.FACEBOOK_PAGE_TOKEN}
            graph = facebook.GraphAPI(token)
            return graph.get_object('{}/ratings'.format(settings.FACEBOOK_PAGE_ID))
        except:
            return {}

    @staticmethod
    def get_facebook_ratings():
        cache_key = 'facebook_ratings'
        ratings = False and cache.get(cache_key)
        if ratings:
            return ratings

        response = FacebookUtils.call_facebook_ratings_api()
        if response and response.get('data', []):
            ratings = response.get('data', [])

            if ratings:
                ratings = ratings[:3]
                cache.set(cache_key, ratings)
        return ratings


class EmailUtils:
    @staticmethod
    def send_subscription_email(email):
        try:
            subject = 'Crown - Newsletter Subscription'
            message = 'Hello,\n Thanks for subscribing us.\n\n You will get notification of latest articles posted on our website.\n\n Please do not reply on this email.'
            email_from = settings.SENDGRID_FROM_EMAIL
            recipient_list = [email, ]
            return send_mail(subject, message, email_from, recipient_list)
        except:
            return 0
