from django.contrib import admin
from django.contrib.admin import display

from apps.hotel.models import Room, RoomType, Hotel, HotelType


class HotelTypeAdmin(admin.ModelAdmin):
    list_display = ('slug', 'name_en', 'name_ar', 'status', 'created_on')
    list_filter = ("status",)
    search_fields = ['slug', 'name_en', 'name_ar']
    prepopulated_fields = {'slug': ('name_en',)}


admin.site.register(HotelType, HotelTypeAdmin)


class HotelAdmin(admin.ModelAdmin):
    list_display = ('slug', 'name_en', 'name_ar', 'status', 'created_on')
    list_filter = ("status",)
    search_fields = ['slug', 'name_en', 'name_ar']
    prepopulated_fields = {'slug': ('name_en',)}


admin.site.register(Hotel, HotelAdmin)


class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ('slug', 'name_en', 'name_ar', 'status', 'created_on')
    list_filter = ("status",)
    search_fields = ['slug', 'name_en', 'name_ar']
    prepopulated_fields = {'slug': ('name_en',)}


admin.site.register(RoomType, RoomTypeAdmin)


class RoomAdmin(admin.ModelAdmin):
    list_display = ('get_type_en', 'get_type_ar', 'status', 'created_on')
    list_filter = ("status",)
    search_fields = ['get_type_en', 'get_type_ar']

    @display(ordering='room__name_ar', description='name_ar')
    def get_type_ar(self, room):
        return room.type.name_ar

    @display(ordering='room__name_en', description='name_en')
    def get_type_en(self, room):
        return room.type.name_en


admin.site.register(Room, RoomAdmin)
