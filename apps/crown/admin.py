from django.contrib import admin

from apps.crown.models import SubscribedUser


class SubscribedUserAdmin(admin.ModelAdmin):
    list_display = ["email"]
    list_filter = ["email"]
    search_fields = ['email']


admin.site.register(SubscribedUser, SubscribedUserAdmin)
