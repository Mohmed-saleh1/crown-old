from . import views
from django.urls import path

urlpatterns = [
    path('type/<slug:slug>/', views.Trips.as_view(), name='Trips'),
    path('country/<slug:slug>/', views.CountryDetails.as_view(), name='Country'),
    path('city/<slug:slug>/', views.CityDetails.as_view(), name='City'),
    path('<slug:slug>/', views.TripDetail.as_view(), name='Trip details'),
]
