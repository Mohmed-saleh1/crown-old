from . import views
from django.urls import path

urlpatterns = [
    path('list/category/<hotel_id>', views.categories_list, name='Categories List'),
    path('list/type/<hotel_id>', views.types_list, name='Types List'),
    path('list/hotel/<city_id>', views.hotels_list, name='Hotels List'),
]
