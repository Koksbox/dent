from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from clinic.views import (
    AboutView,
    BlogView,
    BookingCreateView,
    ContactsView,
    DoctorDetailView,
    DoctorsView,
    DocumentAliasView,
    DocumentDetailView,
    DocumentsView,
    HomeView,
    PricesView,
    ReviewsView,
    ServiceDetailView,
    ServicesView,
)

urlpatterns = [
    path('admin/', include('clinic.panel.urls')),
    path('django-admin/', admin.site.urls),
    path('', HomeView.as_view(), name='home'),
    path('about/', AboutView.as_view(), name='about'),
    path('dentists/', DoctorsView.as_view(), name='doctors'),
    path('dentists/<slug:slug>/', DoctorDetailView.as_view(), name='doctor_detail'),
    path('services/', ServicesView.as_view(), name='services'),
    path('services/<slug:slug>/', ServiceDetailView.as_view(), name='service_detail'),
    path('prices/', PricesView.as_view(), name='prices'),
    path('reviews/', ReviewsView.as_view(), name='reviews'),
    path('blog/', BlogView.as_view(), name='blog'),
    path('documents/', DocumentsView.as_view(), name='documents'),
    path('documents/<slug:slug>/', DocumentDetailView.as_view(), name='document_detail'),
    path('gosgaranty/', DocumentAliasView.as_view(), {'alias': 'gosgaranty'}, name='gosgaranty'),
    path('nalog/', DocumentAliasView.as_view(), {'alias': 'nalog'}, name='nalog'),
    path('docs/', DocumentAliasView.as_view(), {'alias': 'docs'}, name='docs_alias'),
    path('privacy/', DocumentAliasView.as_view(), {'alias': 'privacy'}, name='privacy'),
    path('agreement/', DocumentAliasView.as_view(), {'alias': 'agreement'}, name='agreement'),
    path('contacts/', ContactsView.as_view(), name='contacts'),
    path('api/booking/', BookingCreateView.as_view(), name='booking_create'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
