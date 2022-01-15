from django.urls import path
from . import views

urlpatterns = [
    path("", views.homepage, name="home"),
    path("contactus", views.contactus, name="contactus"),
    path("aboutus", views.aboutus, name="aboutus"),
    path("whyus", views.whyus, name="whyus"),
    path("newsletter/subscribe/", views.newsletter_subscribe, name='newsletter-subscribe')
]
