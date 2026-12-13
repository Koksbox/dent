from django.contrib import admin
from django.utils.html import format_html

from clinic.models import (
    AboutFeature,
    BlogPost,
    Booking,
    DiagnosticBlock,
    DocumentPage,
    Doctor,
    FAQItem,
    HomeStat,
    PriceGroup,
    PriceHighlight,
    PriceItem,
    Promo,
    ReviewPlatform,
    ReviewQuote,
    ServiceCatalogItem,
    ServiceDirection,
    ServiceFAQ,
    ServiceStep,
    SiteSettings,
    Situation,
    ValueCard,
)

admin.site.site_header = 'Вершина — управление сайтом'
admin.site.site_title = 'Админка Вершина'
admin.site.index_title = 'Контент и заявки'


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Клиника', {
            'fields': ('name', 'tagline', 'slogan', 'lead', 'hero_title', 'hero_subtitle', 'about_extra'),
        }),
        ('Контакты', {
            'fields': (
                'address', 'address_note', 'phone_label', 'phone_tel', 'email',
                'whatsapp', 'telegram', 'vk', 'hours', 'map_embed',
            ),
        }),
        ('Реквизиты', {
            'fields': ('legal', 'legal_address', 'director', 'license_text'),
        }),
        ('Прайс', {
            'fields': ('prices_intro',),
        }),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Promo)
class PromoAdmin(admin.ModelAdmin):
    list_display = ('title', 'price', 'is_active', 'updated_at')
    list_filter = ('is_active',)


@admin.register(HomeStat)
class HomeStatAdmin(admin.ModelAdmin):
    list_display = ('value', 'label', 'order')
    list_editable = ('order',)


@admin.register(ValueCard)
class ValueCardAdmin(admin.ModelAdmin):
    list_display = ('num', 'title', 'order')
    list_editable = ('order',)


@admin.register(AboutFeature)
class AboutFeatureAdmin(admin.ModelAdmin):
    list_display = ('title', 'order')
    list_editable = ('order',)


@admin.register(DiagnosticBlock)
class DiagnosticBlockAdmin(admin.ModelAdmin):
    list_display = ('title',)


@admin.register(Situation)
class SituationAdmin(admin.ModelAdmin):
    list_display = ('title', 'link_slug', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'order', 'is_active', 'photo_preview')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name', 'role', 'bio')
    fieldsets = (
        (None, {
            'fields': ('slug', 'name', 'role', 'tags', 'bio', 'since', 'order', 'is_active'),
        }),
        ('Фото', {
            'fields': ('photo', 'photo_path'),
        }),
        ('Образование и курсы', {
            'fields': ('education', 'courses'),
        }),
    )

    @admin.display(description='Фото')
    def photo_preview(self, obj):
        path = obj.photo_rel()
        if not path:
            return '—'
        if obj.photo:
            return format_html('<img src="{}" style="height:40px;border-radius:4px;" />', obj.photo.url)
        return path


class ServiceCatalogItemInline(admin.TabularInline):
    model = ServiceCatalogItem
    extra = 0
    fields = ('item_id', 'title', 'desc', 'price', 'tags', 'keywords', 'order', 'is_active')
    show_change_link = True


class ServiceStepInline(admin.TabularInline):
    model = ServiceStep
    extra = 0
    fields = ('title', 'text', 'order')


class ServiceFAQInline(admin.StackedInline):
    model = ServiceFAQ
    extra = 0
    fields = ('question', 'answer', 'order')


@admin.register(ServiceDirection)
class ServiceDirectionAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('title', 'short', 'keywords')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ServiceCatalogItemInline, ServiceStepInline, ServiceFAQInline]
    fieldsets = (
        ('Каталог', {
            'fields': ('slug', 'title', 'short', 'price_note', 'keywords', 'category', 'order', 'is_active'),
        }),
        ('Страница направления', {
            'fields': (
                'page_title', 'eyebrow', 'lead',
                'signs_title', 'signs',
                'danger_title', 'danger_text',
                'steps_title',
            ),
        }),
    )


@admin.register(ServiceCatalogItem)
class ServiceCatalogItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'direction', 'price', 'order', 'is_active')
    list_editable = ('order', 'is_active', 'price')
    list_filter = ('direction', 'is_active')
    search_fields = ('title', 'desc', 'keywords', 'tags')
    prepopulated_fields = {'item_id': ('title',)}


class PriceItemInline(admin.TabularInline):
    model = PriceItem
    extra = 0
    fields = ('title', 'note', 'price', 'priced', 'promo', 'order', 'is_active')


@admin.register(PriceGroup)
class PriceGroupAdmin(admin.ModelAdmin):
    list_display = ('title', 'group_id', 'link_slug', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    prepopulated_fields = {'group_id': ('title',)}
    inlines = [PriceItemInline]


@admin.register(PriceItem)
class PriceItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'group', 'price', 'promo', 'order', 'is_active')
    list_editable = ('price', 'order', 'is_active')
    list_filter = ('group', 'promo', 'is_active')
    search_fields = ('title', 'note', 'keywords')


@admin.register(PriceHighlight)
class PriceHighlightAdmin(admin.ModelAdmin):
    list_display = ('title', 'price', 'badge', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(ReviewPlatform)
class ReviewPlatformAdmin(admin.ModelAdmin):
    list_display = ('name', 'score', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(ReviewQuote)
class ReviewQuoteAdmin(admin.ModelAdmin):
    list_display = ('author', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(FAQItem)
class FAQItemAdmin(admin.ModelAdmin):
    list_display = ('question', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    search_fields = ('question', 'answer')


@admin.register(DocumentPage)
class DocumentPageAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    search_fields = ('title', 'short', 'lead')
    prepopulated_fields = {'slug': ('title',)}
    fieldsets = (
        (None, {
            'fields': ('slug', 'title', 'short', 'eyebrow', 'lead', 'aliases', 'order', 'is_active'),
        }),
        ('Секции (JSON)', {
            'fields': ('sections',),
            'description': (
                'Список объектов: '
                '{"title": "...", "paragraphs": ["..."], "items": ["..."]}'
            ),
        }),
    )


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'published_at', 'is_published', 'order')
    list_editable = ('is_published', 'order')
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ('title', 'excerpt', 'body')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'name', 'phone', 'status', 'source_short')
    list_filter = ('status', 'created_at')
    list_editable = ('status',)
    search_fields = ('name', 'phone', 'note', 'source')
    readonly_fields = ('created_at', 'consent', 'source')
    date_hierarchy = 'created_at'

    @admin.display(description='Источник')
    def source_short(self, obj):
        if not obj.source:
            return '—'
        return obj.source[:60] + ('…' if len(obj.source) > 60 else '')
