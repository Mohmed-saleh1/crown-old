from django.contrib import admin
from .models import Post


class PostAdmin(admin.ModelAdmin):
    list_display = ('slug', 'title_en', 'title_ar', 'status', 'created_on')
    list_filter = ("status",)
    search_fields = ['slug', 'title_en', 'title_ar']
    prepopulated_fields = {'slug': ('title_en',)}


admin.site.register(Post, PostAdmin)
