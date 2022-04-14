from django import forms
from django.contrib import admin
from django.contrib.admin import display
from django.core.exceptions import ValidationError
from django_admin_listfilter_dropdown.filters import RelatedDropdownFilter, ChoiceDropdownFilter, DropdownFilter

from apps.hotel.models import Room, RoomType, Hotel, RoomCategory, Night, Meal, HotelRate
from apps.trip.models import City, Area


class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ('slug', 'name_en', 'name_ar', 'created_on')
    list_filter = ()
    search_fields = ['slug', 'name_en', 'name_ar']
    prepopulated_fields = {'slug': ('name_en',)}


admin.site.register(RoomType, RoomTypeAdmin)


class RoomCategoryAdmin(admin.ModelAdmin):
    list_display = ('slug', 'name_en', 'name_ar', 'created_on')
    list_filter = ()
    search_fields = ['slug', 'name_en', 'name_ar']
    prepopulated_fields = {'slug': ('name_en',)}


admin.site.register(RoomCategory, RoomCategoryAdmin)


class NightAdmin(admin.ModelAdmin):
    list_display = ('nights',)
    list_filter = ()
    search_fields = []


admin.site.register(Night, NightAdmin)


class MealAdmin(admin.ModelAdmin):
    list_display = ('name_en', 'name_ar')
    list_filter = ()
    search_fields = []
    prepopulated_fields = {'slug': ('name_en',)}


admin.site.register(Meal, MealAdmin)


class RoomInlineFormset(forms.models.BaseInlineFormSet):
    def clean(self):
        try:
            counts = dict()
            for index in range(len(self.forms)):
                if self.forms[index].cleaned_data:
                    roo_category = self.forms[index].cleaned_data['category']
                    room_type = self.forms[index].cleaned_data['type']

                    key = "{}_{}".format(roo_category, room_type)
                    if counts.get(key) is None:
                        counts[key] = 1
                    else:
                        raise ValidationError(message="")
        except Exception as e:
            msg = "Cannot have duplicate rooms configurations"
            raise ValidationError(msg)


class RoomAdminInline(admin.TabularInline):
    model = Room
    formset = RoomInlineFormset
    extra = 1


class CityListFilter(admin.SimpleListFilter):
    """
    This filter is an example of how to combine two different Filters to work together.
    """
    # Human-readable title which will be displayed in the right admin sidebar just above the filter
    # options.
    title = 'city'

    # Parameter for the filter that will be used in the URL query.
    parameter_name = 'area_city__id__exact'

    # Custom attributes
    related_filter_parameter = 'area_city__country__id__exact'

    def lookups(self, request, model_admin):
        list_of_questions = []
        queryset = City.objects.order_by('country_id')
        if self.related_filter_parameter in request.GET:
            queryset = queryset.filter(country_id=request.GET[self.related_filter_parameter])
        for city in queryset:
            list_of_questions.append(
                (str(city.id), city.__str__())
            )
        return sorted(list_of_questions, key=lambda tp: tp[1])

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(area__city_id=self.value())
        return queryset


class HotelRateAdmin(admin.ModelAdmin):
    list_display = ('rate', 'profit', 'created_on')
    list_filter = ()
    search_fields = []


admin.site.register(HotelRate, HotelRateAdmin)


class HotelAdmin(admin.ModelAdmin):
    list_display = ('name_en', 'name_ar', 'slug', 'get_country', 'get_city', 'rate')
    list_filter = (('rate', RelatedDropdownFilter), ('area__city__country', RelatedDropdownFilter), CityListFilter)
    search_fields = ['slug', 'name_en', 'name_ar', 'rate']
    prepopulated_fields = {'slug': ('name_en',)}
    inlines = (RoomAdminInline,)

    @display(ordering='country', description='country')
    def get_country(self, hotel):
        return hotel.area.city.country

    @display(ordering='city', description='city')
    def get_city(self, hotel):
        return hotel.area.city


admin.site.register(Hotel, HotelAdmin)
