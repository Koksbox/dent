"""Доступ к контенту сайта из БД с запасным чтением из статических данных."""

from clinic import data as static_data
from clinic import documents_data as static_docs
from clinic import services_data as static_services
from clinic.models import (
    AboutFeature,
    BlogPost,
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
    SiteSettings,
    Situation,
    ValueCard,
)


def _db_ready():
    try:
        return SiteSettings.objects.exists() or ServiceDirection.objects.exists()
    except Exception:
        return False


def get_clinic():
    if not _db_ready():
        return static_data.CLINIC
    s = SiteSettings.load()
    return {
        'name': s.name,
        'tagline': s.tagline,
        'slogan': s.slogan,
        'lead': s.lead,
        'hero_title': s.hero_title,
        'hero_subtitle': s.hero_subtitle,
        'about_extra': s.about_extra,
    }


def get_contacts():
    if not _db_ready():
        return static_data.CONTACTS
    s = SiteSettings.load()
    return {
        'address': s.address,
        'address_note': s.address_note,
        'phones': [{'label': s.phone_label, 'tel': s.phone_tel}] if s.phone_label else [],
        'email': s.email,
        'whatsapp': s.whatsapp,
        'telegram': s.telegram,
        'vk': s.vk,
        'hours': s.hours_list(),
        'legal': s.legal,
        'legal_address': s.legal_address,
        'director': s.director,
        'license': s.license_text,
    }


def get_promo():
    promo = Promo.objects.filter(is_active=True).order_by('-updated_at').first()
    if not promo:
        return static_data.PROMO
    return {
        'title': promo.title,
        'brand': promo.brand,
        'price': promo.price,
        'badge': promo.badge,
        'items': promo.items_list(),
    }


def get_home_stats():
    rows = list(HomeStat.objects.all())
    if not rows:
        return static_data.HOME_STATS
    return [{'value': r.value, 'label': r.label} for r in rows]


def get_values():
    rows = list(ValueCard.objects.all())
    if not rows:
        return static_data.VALUES
    return [{'num': r.num, 'title': r.title, 'text': r.text} for r in rows]


def get_about_features():
    rows = list(AboutFeature.objects.all())
    if not rows:
        return static_data.ABOUT_FEATURES
    return [{'title': r.title, 'text': r.text} for r in rows]


def get_diagnostic():
    block = DiagnosticBlock.objects.order_by('id').first()
    if not block:
        return static_data.DIAGNOSTIC
    return {
        'title': block.title,
        'text': block.text,
        'includes': block.includes_list(),
    }


def get_situations(limit=None):
    rows = list(Situation.objects.filter(is_active=True))
    if not rows:
        data = static_data.SITUATIONS
        return data[:limit] if limit else data
    result = [
        {
            'title': r.title,
            'items': r.items_list(),
            'link': r.link_slug,
        }
        for r in rows
    ]
    return result[:limit] if limit else result


def _doctor_dict(d: Doctor):
    return {
        'slug': d.slug,
        'name': d.name,
        'role': d.role,
        'photo': d.photo_rel(),
        'tags': d.tags_list(),
        'bio': d.bio,
        'since': d.since,
        'education': d.education_list(),
        'courses': d.courses_list(),
    }


def get_doctors(limit=None):
    rows = list(Doctor.objects.filter(is_active=True))
    if not rows:
        data = static_data.DOCTORS
        return data[:limit] if limit else data
    result = [_doctor_dict(d) for d in rows]
    return result[:limit] if limit else result


def get_doctor(slug):
    doc = Doctor.objects.filter(is_active=True, slug=slug).first()
    if doc:
        return _doctor_dict(doc)
    return static_data.DOCTORS_BY_SLUG.get(slug)


def get_services_index(limit=None):
    rows = list(ServiceDirection.objects.filter(is_active=True))
    if not rows:
        data = static_services.SERVICES_INDEX
        return data[:limit] if limit else data
    result = [
        {
            'slug': r.slug,
            'category': r.category or r.slug,
            'title': r.title,
            'short': r.short,
            'price_note': r.price_note,
            'keywords': r.keywords,
        }
        for r in rows
    ]
    return result[:limit] if limit else result


def _catalog_item_dict(item: ServiceCatalogItem):
    return {
        'id': item.item_id,
        'title': item.title,
        'desc': item.desc,
        'price': item.price,
        'category': item.direction.category or item.direction.slug,
        'page': item.direction.slug,
        'tags': item.tags_list(),
        'keywords': item.keywords,
    }


def get_services_catalog():
    rows = list(
        ServiceCatalogItem.objects.filter(is_active=True, direction__is_active=True)
        .select_related('direction')
    )
    if not rows:
        return static_services.SERVICES_CATALOG
    return [_catalog_item_dict(i) for i in rows]


def get_service_groups():
    directions = get_services_index()
    catalog = get_services_catalog()
    groups = []
    for direction in directions:
        items = [item for item in catalog if item['page'] == direction['slug']]
        groups.append({**direction, 'items': items})
    return groups


def get_service_page(slug):
    direction = ServiceDirection.objects.filter(is_active=True, slug=slug).first()
    if not direction:
        return static_services.SERVICE_PAGES.get(slug)

    return {
        'title': direction.page_title or direction.title,
        'eyebrow': direction.eyebrow,
        'lead': direction.lead,
        'highlights': [],
        'signs_title': direction.signs_title,
        'signs': direction.signs_list(),
        'danger_title': direction.danger_title,
        'danger_text': direction.danger_text,
        'steps_title': direction.steps_title,
        'steps': [
            {'title': s.title, 'text': s.text}
            for s in direction.steps.all()
        ],
        'faq': [
            {'q': f.question, 'a': f.answer}
            for f in direction.faqs.all()
        ],
    }


def get_related_services(slug):
    direction = ServiceDirection.objects.filter(slug=slug, is_active=True).first()
    if not direction:
        return [i for i in static_services.SERVICES_CATALOG if i['page'] == slug]
    return [
        _catalog_item_dict(i)
        for i in direction.catalog_items.filter(is_active=True)
    ]


def get_prices_intro():
    if SiteSettings.objects.exists():
        s = SiteSettings.load()
        if s.prices_intro:
            return s.prices_intro
    return static_data.PRICES_INTRO


def get_price_highlights():
    rows = list(PriceHighlight.objects.filter(is_active=True))
    if not rows:
        return static_data.PRICE_HIGHLIGHTS
    return [
        {
            'title': r.title,
            'price': r.price,
            'note': r.note,
            'link': r.link_slug,
            'badge': r.badge,
        }
        for r in rows
    ]


def get_price_groups():
    groups = list(PriceGroup.objects.filter(is_active=True).prefetch_related('items'))
    if not groups:
        return static_data.PRICE_GROUPS
    result = []
    for g in groups:
        items = [
            {
                'title': i.title,
                'note': i.note,
                'price': i.price,
                'priced': i.priced,
                'promo': i.promo,
                'keywords': i.keywords,
            }
            for i in g.items.filter(is_active=True)
        ]
        result.append({
            'id': g.group_id,
            'title': g.title,
            'link': g.link_slug,
            'items': items,
        })
    return result


def get_price_items():
    groups = get_price_groups()
    items = []
    for g in groups:
        for item in g['items']:
            items.append({**item, 'group': g['id'], 'group_title': g['title'], 'link': g['link']})
    return items


def get_price_filters():
    return static_data.PRICE_FILTERS


def get_review_platforms():
    rows = list(ReviewPlatform.objects.filter(is_active=True))
    if not rows:
        return static_data.REVIEWS_PLATFORMS
    return [
        {
            'name': r.name,
            'score': r.score,
            'count': r.count,
            'note': r.note,
            'url': r.url,
            'icon': r.icon,
        }
        for r in rows
    ]


def get_review_quotes():
    rows = list(ReviewQuote.objects.filter(is_active=True))
    if not rows:
        return static_data.REVIEW_QUOTES
    return [{'text': r.text, 'author': r.author} for r in rows]


def get_faq():
    rows = list(FAQItem.objects.filter(is_active=True))
    if not rows:
        return static_data.FAQ
    return [{'question': r.question, 'answer': r.answer} for r in rows]


def get_documents_index():
    rows = list(DocumentPage.objects.filter(is_active=True))
    if not rows:
        return static_docs.DOCUMENTS_INDEX
    return [{'slug': r.slug, 'title': r.title, 'short': r.short} for r in rows]


def get_document(slug):
    page = DocumentPage.objects.filter(is_active=True, slug=slug).first()
    if not page:
        return static_docs.DOCUMENT_PAGES.get(slug)
    return {
        'title': page.title,
        'eyebrow': page.eyebrow,
        'lead': page.lead,
        'sections': page.sections or [],
    }


def get_document_alias(alias):
    for page in DocumentPage.objects.filter(is_active=True):
        if alias in page.aliases_list():
            return page.slug
    return static_docs.DOCUMENT_ALIASES.get(alias)


def get_blog_intro():
    return static_docs.BLOG_INTRO


def get_blog_posts():
    rows = list(BlogPost.objects.filter(is_published=True))
    if not rows:
        return static_docs.BLOG_POSTS
    return [
        {
            'slug': r.slug,
            'title': r.title,
            'excerpt': r.excerpt,
            'body': r.body,
            'date': r.published_at.isoformat() if r.published_at else '',
        }
        for r in rows
    ]


def get_map_embed():
    if SiteSettings.objects.exists():
        s = SiteSettings.load()
        if s.map_embed:
            return s.map_embed
    return (
        'https://yandex.ru/map-widget/v1/?ll=55.9465%2C53.6236&z=17'
        '&pt=55.9465%2C53.6236%2Cpm2rdm'
        '&l=map'
        '&text=%D0%A1%D1%82%D0%B5%D1%80%D0%BB%D0%B8%D1%82%D0%B0%D0%BC%D0%B0%D0%BA%2C%20'
        '%D1%83%D0%BB.%20%D0%9E%D1%81%D1%82%D1%80%D0%BE%D0%B2%D1%81%D0%BA%D0%BE%D0%B3%D0%BE%2C%201%D0%90'
    )
