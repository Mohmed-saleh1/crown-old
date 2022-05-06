from django.contrib import admin, messages
from django.http import HttpResponseRedirect

from apps.crown.models import SubscribedUser, Newsletter


class SubscribedUserAdmin(admin.ModelAdmin):
    list_display = ["email"]
    list_filter = ["email"]
    search_fields = ['email']


admin.site.register(SubscribedUser, SubscribedUserAdmin)


class NewsletterAdmin(admin.ModelAdmin):
    list_display = ('subject', 'created_on')
    list_filter = ("subject",)
    search_fields = ['subject']
    prepopulated_fields = {'slug': ('subject',)}

    def response_change(self, request, obj):
        if "_send" in request.POST:
            slug = request.POST.get('slug', None)
            if slug:
                newsletter = Newsletter.objects.get(slug=slug)
                if newsletter and newsletter.content and newsletter.subject:
                    newsletter.send(request)
                    self.message_user(request, "Emails Sent!")
                    return HttpResponseRedirect(".")
            self.message_user(request, "Something went wrong!", level=messages.ERROR)
            return HttpResponseRedirect(".")
        return super().response_change(request, obj)


admin.site.register(Newsletter, NewsletterAdmin)
