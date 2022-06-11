from django.contrib import admin, messages
from django.http import HttpResponseRedirect

from apps.crown.models import SubscribedUser, Newsletter
from apps.mailing.models import MailingUser, MailingGroup, Email


class MailingUserAdmin(admin.ModelAdmin):
    list_display = ["email", 'name']
    list_filter = []
    search_fields = ['email', 'name']


admin.site.register(MailingUser, MailingUserAdmin)


class MailingGroupAdmin(admin.ModelAdmin):
    list_display = ['name']
    list_filter = []
    search_fields = ['name']


admin.site.register(MailingGroup, MailingGroupAdmin)


class EmailAdmin(admin.ModelAdmin):
    list_display = ('subject', 'created_on')
    list_filter = ("subject",)
    search_fields = ['subject']
    prepopulated_fields = {'slug': ('subject',)}
    dynamic_raw_id_fields = ('groups'),

    def response_change(self, request, obj):
        if "_send" in request.POST:
            slug = request.POST.get('slug', None)
            if slug:
                email = Email.objects.get(slug=slug)
                if email and Email.content and email.subject:
                    email.send(request)
                    self.message_user(request, "Emails Sent!")
                    return HttpResponseRedirect(".")
            self.message_user(request, "Something went wrong!", level=messages.ERROR)
            return HttpResponseRedirect(".")
        return super().response_change(request, obj)


admin.site.register(Email, EmailAdmin)
