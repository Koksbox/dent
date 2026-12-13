from django.urls import path

from clinic.panel import views as v

urlpatterns = [
    path('login/', v.PanelLoginView.as_view(), name='panel_login'),
    path('logout/', v.PanelLogoutView.as_view(), name='panel_logout'),
    path('', v.DashboardView.as_view(), name='panel_dashboard'),
    path('settings/', v.SettingsEditView.as_view(), name='panel_settings'),
    path('promo/', v.PromoEditView.as_view(), name='panel_promo'),
    path('diagnostic/', v.DiagnosticEditView.as_view(), name='panel_diagnostic'),

    path('bookings/', v.BookingListView.as_view(), name='panel_bookings'),
    path('bookings/<int:pk>/', v.BookingUpdateView.as_view(), name='panel_booking_edit'),
    path('bookings/<int:pk>/delete/', v.BookingDeleteView.as_view(), name='panel_booking_delete'),
    path('bookings/<int:pk>/status/', v.BookingStatusView.as_view(), name='panel_booking_status'),

    path('doctors/', v.DoctorListView.as_view(), name='panel_doctors'),
    path('doctors/new/', v.DoctorCreateView.as_view(), name='panel_doctor_create'),
    path('doctors/<int:pk>/', v.DoctorUpdateView.as_view(), name='panel_doctor_edit'),
    path('doctors/<int:pk>/delete/', v.DoctorDeleteView.as_view(), name='panel_doctor_delete'),

    path('directions/', v.DirectionListView.as_view(), name='panel_directions'),
    path('directions/new/', v.DirectionCreateView.as_view(), name='panel_direction_create'),
    path('directions/<int:pk>/', v.DirectionUpdateView.as_view(), name='panel_direction_edit'),
    path('directions/<int:pk>/delete/', v.DirectionDeleteView.as_view(), name='panel_direction_delete'),

    path('catalog/', v.CatalogItemListView.as_view(), name='panel_catalog'),
    path('catalog/new/', v.CatalogItemCreateView.as_view(), name='panel_catalog_create'),
    path('catalog/<int:pk>/', v.CatalogItemUpdateView.as_view(), name='panel_catalog_edit'),
    path('catalog/<int:pk>/delete/', v.CatalogItemDeleteView.as_view(), name='panel_catalog_delete'),

    path('steps/', v.StepListView.as_view(), name='panel_steps'),
    path('steps/new/', v.StepCreateView.as_view(), name='panel_step_create'),
    path('steps/<int:pk>/', v.StepUpdateView.as_view(), name='panel_step_edit'),
    path('steps/<int:pk>/delete/', v.StepDeleteView.as_view(), name='panel_step_delete'),

    path('service-faq/', v.ServiceFAQListView.as_view(), name='panel_service_faq'),
    path('service-faq/new/', v.ServiceFAQCreateView.as_view(), name='panel_service_faq_create'),
    path('service-faq/<int:pk>/', v.ServiceFAQUpdateView.as_view(), name='panel_service_faq_edit'),
    path('service-faq/<int:pk>/delete/', v.ServiceFAQDeleteView.as_view(), name='panel_service_faq_delete'),

    path('price-groups/', v.PriceGroupListView.as_view(), name='panel_price_groups'),
    path('price-groups/new/', v.PriceGroupCreateView.as_view(), name='panel_price_group_create'),
    path('price-groups/<int:pk>/', v.PriceGroupUpdateView.as_view(), name='panel_price_group_edit'),
    path('price-groups/<int:pk>/delete/', v.PriceGroupDeleteView.as_view(), name='panel_price_group_delete'),

    path('price-items/', v.PriceItemListView.as_view(), name='panel_price_items'),
    path('price-items/new/', v.PriceItemCreateView.as_view(), name='panel_price_item_create'),
    path('price-items/<int:pk>/', v.PriceItemUpdateView.as_view(), name='panel_price_item_edit'),
    path('price-items/<int:pk>/delete/', v.PriceItemDeleteView.as_view(), name='panel_price_item_delete'),

    path('price-highlights/', v.PriceHighlightListView.as_view(), name='panel_price_highlights'),
    path('price-highlights/new/', v.PriceHighlightCreateView.as_view(), name='panel_price_highlight_create'),
    path('price-highlights/<int:pk>/', v.PriceHighlightUpdateView.as_view(), name='panel_price_highlight_edit'),
    path('price-highlights/<int:pk>/delete/', v.PriceHighlightDeleteView.as_view(), name='panel_price_highlight_delete'),

    path('faq/', v.FAQListView.as_view(), name='panel_faq'),
    path('faq/new/', v.FAQCreateView.as_view(), name='panel_faq_create'),
    path('faq/<int:pk>/', v.FAQUpdateView.as_view(), name='panel_faq_edit'),
    path('faq/<int:pk>/delete/', v.FAQDeleteView.as_view(), name='panel_faq_delete'),

    path('platforms/', v.ReviewPlatformListView.as_view(), name='panel_platforms'),
    path('platforms/new/', v.ReviewPlatformCreateView.as_view(), name='panel_platform_create'),
    path('platforms/<int:pk>/', v.ReviewPlatformUpdateView.as_view(), name='panel_platform_edit'),
    path('platforms/<int:pk>/delete/', v.ReviewPlatformDeleteView.as_view(), name='panel_platform_delete'),

    path('quotes/', v.ReviewQuoteListView.as_view(), name='panel_quotes'),
    path('quotes/new/', v.ReviewQuoteCreateView.as_view(), name='panel_quote_create'),
    path('quotes/<int:pk>/', v.ReviewQuoteUpdateView.as_view(), name='panel_quote_edit'),
    path('quotes/<int:pk>/delete/', v.ReviewQuoteDeleteView.as_view(), name='panel_quote_delete'),

    path('situations/', v.SituationListView.as_view(), name='panel_situations'),
    path('situations/new/', v.SituationCreateView.as_view(), name='panel_situation_create'),
    path('situations/<int:pk>/', v.SituationUpdateView.as_view(), name='panel_situation_edit'),
    path('situations/<int:pk>/delete/', v.SituationDeleteView.as_view(), name='panel_situation_delete'),

    path('stats/', v.HomeStatListView.as_view(), name='panel_stats'),
    path('stats/new/', v.HomeStatCreateView.as_view(), name='panel_stat_create'),
    path('stats/<int:pk>/', v.HomeStatUpdateView.as_view(), name='panel_stat_edit'),
    path('stats/<int:pk>/delete/', v.HomeStatDeleteView.as_view(), name='panel_stat_delete'),

    path('values/', v.ValueListView.as_view(), name='panel_values'),
    path('values/new/', v.ValueCreateView.as_view(), name='panel_value_create'),
    path('values/<int:pk>/', v.ValueUpdateView.as_view(), name='panel_value_edit'),
    path('values/<int:pk>/delete/', v.ValueDeleteView.as_view(), name='panel_value_delete'),

    path('about-features/', v.AboutFeatureListView.as_view(), name='panel_about_features'),
    path('about-features/new/', v.AboutFeatureCreateView.as_view(), name='panel_about_feature_create'),
    path('about-features/<int:pk>/', v.AboutFeatureUpdateView.as_view(), name='panel_about_feature_edit'),
    path('about-features/<int:pk>/delete/', v.AboutFeatureDeleteView.as_view(), name='panel_about_feature_delete'),

    path('documents/', v.DocumentListView.as_view(), name='panel_documents'),
    path('documents/new/', v.DocumentCreateView.as_view(), name='panel_document_create'),
    path('documents/<int:pk>/', v.DocumentUpdateView.as_view(), name='panel_document_edit'),
    path('documents/<int:pk>/delete/', v.DocumentDeleteView.as_view(), name='panel_document_delete'),

    path('blog/', v.BlogListView.as_view(), name='panel_blog'),
    path('blog/new/', v.BlogCreateView.as_view(), name='panel_blog_create'),
    path('blog/<int:pk>/', v.BlogUpdateView.as_view(), name='panel_blog_edit'),
    path('blog/<int:pk>/delete/', v.BlogDeleteView.as_view(), name='panel_blog_delete'),
]
