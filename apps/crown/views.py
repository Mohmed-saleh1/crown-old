import re
from django.utils.translation import gettext as _

from django.http import JsonResponse
from django.shortcuts import render

from apps.blog.models import Post
from apps.crown.models import SubscribedUser
from apps.crown.utils import FacebookUtils, EmailUtils
from apps.trip.models import Trip


def homepage(request):
    post_list = Post.objects.filter(status=1).order_by('-created_on').all()[:3]
    latest_trips = Trip.objects.filter(status=1).order_by('-created_on').all()[:4]
    return render(request, 'crown/index.html',
                  context={'post_list': post_list, 'latest_trips': latest_trips})


def contactus(request):
    return render(request, 'crown/contact_us.html', context={})


def aboutus(request):
    return render(request, 'crown/about_us.html', context={})


def whyus(request):
    return render(request, 'crown/why_us.html', context={})


def newsletter_subscribe(request):
    res = JsonResponse({'status': 'failed', 'msg': _('invalid_request')})
    if request.method == 'POST':
        post_data = request.POST.copy()
        email = post_data.get("email", None)
        if email:
            email = str.strip(email)

        if not email:
            res = JsonResponse({'status': 'failed', 'msg': _('email_address_required')})
        elif SubscribedUser.objects.filter(email=email).all():
            res = JsonResponse({'status': 'failed', 'msg': _('email_address_exists')})
        elif not re.match(r'([A-Za-z0-9]+[.-_])*[A-Za-z0-9]+@[A-Za-z0-9-]+(\.[A-Z|a-z]{2,})+', email):
            res = JsonResponse({'status': 'failed', 'msg': _("invalid_email_address")})
        else:
            subscribed_users = SubscribedUser()
            subscribed_users.email = email
            subscribed_users.save()

            # send a confirmation mail
            EmailUtils.send_subscription_email(email)

            res = JsonResponse({'status': 'success', 'msg': _('subscribed_successfully')})
    return res
