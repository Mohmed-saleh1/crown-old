from . import views
from django.urls import path

from .views import AjaxChainedView

urlpatterns = [
    path('type/<slug:slug>/', views.Trips.as_view(), name='Trips'),
    path('country/<slug:slug>/', views.CountryDetails.as_view(), name='Country'),
    path('city/<slug:slug>/', views.CityDetails.as_view(), name='City'),
    path('place/<slug:slug>/', views.PlaceDetails.as_view(), name='Place'),
    path('<slug:slug>/', views.TripDetail.as_view(), name='Trip details'),
    path(r'^ajax/custom-chained-view-url/$', AjaxChainedView.as_view(), name='ajax_chained_view'),
    path('list/city/<country_id>', views.cities_list, name='Cities List'),
    path('list/place/<city_id>', views.places_list, name='Places List'),
    path('list/area/<city_id>', views.places_list, name='Areas List'),
]
