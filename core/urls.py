from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from django.utils.translation import gettext_lazy as _

from core import settings

urlpatterns = i18n_patterns(
    path('admin/dynamic_raw_id/', include('dynamic_raw_id.urls')),
    path(_('admin/'), admin.site.urls),
    path('translations/', include('rosetta.urls')),
    path("", include("apps.crown.urls")),
    path('blogs/', include('apps.blog.urls')),
    path('trip/', include('apps.trip.urls')),
    path('ckeditor/', include('ckeditor_uploader.urls')),
    path(r'^_nested_admin/', include('nested_admin.urls')),
    path('hotel/', include('apps.hotel.urls')),
    path('reservation/', include('apps.reservation.urls')),
)

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
handler404 = "core.views.page_not_found_view"
