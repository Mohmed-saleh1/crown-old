from clever_selects.form_fields import ChainedModelChoiceField
from django import forms
from django.contrib import admin
from django.contrib.admin import display
from django.contrib.admin.widgets import RelatedFieldWidgetWrapper
from django.core.exceptions import ValidationError
from django.forms import ModelChoiceField
from django.urls import reverse_lazy
from django_admin_listfilter_dropdown.filters import RelatedDropdownFilter, ChoiceDropdownFilter, DropdownFilter

from apps.hotel.models import Room, RoomType, Hotel, RoomCategory, Night, Meal, HotelRate
from apps.trip.models import City, Area, Country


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


class HotelForm(forms.ModelForm):
    country = ModelChoiceField(queryset=Country.objects.all())
    city = ModelChoiceField(queryset=City.objects.all())
    area = ModelChoiceField(queryset=Area.objects.all())

    def __init__(self, *args, **kwargs):
        super(HotelForm, self).__init__(*args, **kwargs)

        country_list = [('', '---------')] + [(i.id, i.__str__()) for i in Country.objects.all()]
        try:
            self.initial['country'] = kwargs['instance'].area.city.country.id
        except:
            pass

        try:
            self.initial['city'] = kwargs['instance'].area.city.id
            city_init_form = [('', '---------')] + [(i.id, i.__str__()) for i in City.objects.filter(
                country=kwargs['instance'].area.city.country.id
            )]
        except:
            city_init_form = [('', '---------')]

        try:
            rel = Hotel._meta.get_field('place').remote_field
            self.fields['place'].widget = RelatedFieldWidgetWrapper(self.fields['place'].widget, rel, self.admin_site,
                                                                    can_change_related=True)

            self.fields['place'].widget.choices = [('', '---------')] + [(i.id, i.__str__()) for i in
                                                                         Area.objects.filter(city_id=kwargs[
                                                                             'instance'].area.city.id).all()]
            self.initial['place'] = kwargs['instance'].area.id
        except:
            pass

        self.fields['country'].widget = forms.Select(
            attrs={
                'id': 'id_country',
                'onchange': 'getCity(this.value)',
                'style': 'width:300px'
            },
            choices=country_list,
        )
        self.fields['city'].widget = forms.Select(
            attrs={
                'id': 'id_city',
                'onchange': 'getArea(this.value)',
                'style': 'width:300px'
            },
            choices=city_init_form
        )

    class Meta:
        model = Hotel
        exclude = []


class HotelAdmin(admin.ModelAdmin):
    form = HotelForm
    list_display = ('name_en', 'name_ar', 'slug', 'get_country', 'get_city', 'rate')
    list_filter = (('rate', RelatedDropdownFilter), ('area__city__country', RelatedDropdownFilter), CityListFilter)
    search_fields = ['slug', 'name_en', 'name_ar']
    prepopulated_fields = {'slug': ('name_en',)}
    inlines = (RoomAdminInline,)

    def __init__(self, model, admin_site):
        self.form.admin_site = admin_site
        super(HotelAdmin, self).__init__(model, admin_site)

    @display(ordering='country', description='country')
    def get_country(self, hotel):
        return hotel.area.city.country

    @display(ordering='city', description='city')
    def get_city(self, hotel):
        return hotel.area.city

    def get_fields(self, request, obj=None, **kwargs):
        fields = super().get_fields(request, obj)
        fields.remove('city')
        fields.insert(fields.index('area'), 'city')

        fields.remove('country')
        fields.insert(fields.index('city'), 'country')

        return fields

    class Media:
        js = (
            "//ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
            "js/chained-area.js"
        )


admin.site.register(Hotel, HotelAdmin)
