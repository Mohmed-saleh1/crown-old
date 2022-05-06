import facebook
from django.core.cache import cache
from django.core.mail import send_mail

import core.settings as settings
import unicodedata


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
        if False and ratings:
            return ratings

        filtered_ratings = list()
        response = FacebookUtils.call_facebook_ratings_api()
        if response and response.get('data', []):
            ratings = response.get('data', [])

            if ratings:
                count = 0
                for rating in ratings:
                    if rating.get('recommendation_type') == 'positive' and rating.get('review_text') is not None:
                        rating['review_text'] = FacebookUtils.remove_control_characters(rating['review_text'])
                        filtered_ratings.append(rating)
                        count = count + 1
                        if count >= 3:
                            break
                if filtered_ratings:
                    cache.set(cache_key, ratings)
        return filtered_ratings

    @staticmethod
    def remove_control_characters(s):
        return ''.join(
            c for c in s if not (unicodedata.category(c).startswith('C') or unicodedata.category(c).startswith('So')))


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

    @staticmethod
    def send_subscription_email_newsletter(email, subject, content):
        try:
            email_from = settings.SENDGRID_FROM_EMAIL
            recipient_list = [email, ]
            return send_mail(subject, None, email_from, recipient_list, html_message=content)
        except:
            return 0
