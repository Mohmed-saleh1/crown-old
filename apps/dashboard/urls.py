from django.urls import path
from . import views

urlpatterns = [
    path("dashbaord/", views.homepage, name="home"),
]
