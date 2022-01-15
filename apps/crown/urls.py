from django.urls import path
from . import views

urlpatterns = [
    path("", views.homepage, name="Home"),
    path("contactus", views.contactus, name="Contact-us"),
    path("aboutus", views.aboutus, name="About-us"),
    path("whyus", views.whyus, name="Why-us"),
    path("newsletter/subscribe/", views.newsletter_subscribe, name='Newsletter-subscribe')
]
