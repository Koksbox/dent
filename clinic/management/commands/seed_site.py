"""Загрузка текущего контента сайта в базу для управления через админку."""

from django.core.management.base import BaseCommand
from django.db import transaction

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
    ServiceFAQ,
    ServiceStep,
    SiteSettings,
    Situation,
    ValueCard,
)


class Command(BaseCommand):
    help = 'Заполняет БД контентом сайта (можно запускать повторно — обновляет записи)'

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write('Загрузка настроек…')
        self._seed_settings()
        self._seed_promo()
        self._seed_home()
        self._seed_doctors()
        self._seed_services()
        self._seed_prices()
        self._seed_reviews()
        self._seed_faq()
        self._seed_documents()
        self._seed_blog()
        self.stdout.write(self.style.SUCCESS('Готово. Откройте /admin/'))

    def _seed_settings(self):
        clinic = static_data.CLINIC
        contacts = static_data.CONTACTS
        phone = contacts['phones'][0] if contacts.get('phones') else {}
        SiteSettings.objects.update_or_create(
            id=1,
            defaults={
                'name': clinic['name'],
                'tagline': clinic.get('tagline', ''),
                'slogan': clinic.get('slogan', ''),
                'lead': clinic.get('lead', ''),
                'hero_title': clinic.get('hero_title', ''),
                'hero_subtitle': clinic.get('hero_subtitle', ''),
                'about_extra': clinic.get('about_extra', ''),
                'address': contacts.get('address', ''),
                'address_note': contacts.get('address_note', ''),
                'phone_label': phone.get('label', ''),
                'phone_tel': phone.get('tel', ''),
                'email': contacts.get('email', ''),
                'whatsapp': contacts.get('whatsapp', ''),
                'telegram': contacts.get('telegram', ''),
                'vk': contacts.get('vk', ''),
                'hours': '\n'.join(contacts.get('hours', [])),
                'legal': contacts.get('legal', ''),
                'legal_address': contacts.get('legal_address', ''),
                'director': contacts.get('director', ''),
                'license_text': contacts.get('license', ''),
                'prices_intro': static_data.PRICES_INTRO,
                'map_embed': (
                    'https://yandex.ru/map-widget/v1/?ll=55.9465%2C53.6236&z=17'
                    '&pt=55.9465%2C53.6236%2Cpm2rdm&l=map'
                ),
            },
        )

    def _seed_promo(self):
        promo = static_data.PROMO
        Promo.objects.update_or_create(
            title=promo['title'],
            defaults={
                'brand': promo.get('brand', ''),
                'price': promo['price'],
                'badge': promo.get('badge', ''),
                'items': '\n'.join(promo.get('items', [])),
                'is_active': True,
            },
        )

    def _seed_home(self):
        HomeStat.objects.all().delete()
        for i, row in enumerate(static_data.HOME_STATS):
            HomeStat.objects.create(value=row['value'], label=row['label'], order=i)

        ValueCard.objects.all().delete()
        for i, row in enumerate(static_data.VALUES):
            ValueCard.objects.create(
                num=row.get('num', ''),
                title=row['title'],
                text=row['text'],
                order=i,
            )

        AboutFeature.objects.all().delete()
        for i, row in enumerate(static_data.ABOUT_FEATURES):
            AboutFeature.objects.create(title=row['title'], text=row['text'], order=i)

        diag = static_data.DIAGNOSTIC
        DiagnosticBlock.objects.all().delete()
        DiagnosticBlock.objects.create(
            title=diag['title'],
            text=diag['text'],
            includes='\n'.join(diag.get('includes', [])),
        )

        Situation.objects.all().delete()
        for i, row in enumerate(static_data.SITUATIONS):
            Situation.objects.create(
                title=row['title'],
                items='\n'.join(row.get('items', [])),
                link_slug=row['link'],
                order=i,
            )

    def _seed_doctors(self):
        for i, row in enumerate(static_data.DOCTORS):
            Doctor.objects.update_or_create(
                slug=row['slug'],
                defaults={
                    'name': row['name'],
                    'role': row['role'],
                    'photo_path': row.get('photo', ''),
                    'tags': ', '.join(row.get('tags', [])),
                    'bio': row.get('bio', ''),
                    'since': row.get('since', ''),
                    'education': '\n'.join(row.get('education', [])),
                    'courses': '\n'.join(row.get('courses', [])),
                    'order': i,
                    'is_active': True,
                },
            )

    def _seed_services(self):
        pages = static_services.SERVICE_PAGES
        for i, row in enumerate(static_services.SERVICES_INDEX):
            page = pages.get(row['slug'], {})
            direction, _ = ServiceDirection.objects.update_or_create(
                slug=row['slug'],
                defaults={
                    'title': row['title'],
                    'short': row.get('short', ''),
                    'price_note': row.get('price_note', ''),
                    'keywords': row.get('keywords', ''),
                    'category': row.get('category', ''),
                    'order': i,
                    'is_active': True,
                    'page_title': page.get('title', row['title']),
                    'eyebrow': page.get('eyebrow', ''),
                    'lead': page.get('lead', ''),
                    'signs_title': page.get('signs_title', ''),
                    'signs': '\n'.join(page.get('signs', [])),
                    'danger_title': page.get('danger_title', ''),
                    'danger_text': page.get('danger_text', ''),
                    'steps_title': page.get('steps_title', ''),
                },
            )
            direction.steps.all().delete()
            for j, step in enumerate(page.get('steps', [])):
                ServiceStep.objects.create(
                    direction=direction,
                    title=step['title'],
                    text=step.get('text', ''),
                    order=j,
                )
            direction.faqs.all().delete()
            for j, faq in enumerate(page.get('faq', [])):
                ServiceFAQ.objects.create(
                    direction=direction,
                    question=faq['q'],
                    answer=faq['a'],
                    order=j,
                )

        for i, item in enumerate(static_services.SERVICES_CATALOG):
            direction = ServiceDirection.objects.filter(slug=item['page']).first()
            if not direction:
                continue
            ServiceCatalogItem.objects.update_or_create(
                direction=direction,
                item_id=item['id'],
                defaults={
                    'title': item['title'],
                    'desc': item.get('desc', ''),
                    'price': item.get('price', ''),
                    'tags': ', '.join(item.get('tags', [])),
                    'keywords': item.get('keywords', ''),
                    'order': i,
                    'is_active': True,
                },
            )

    def _seed_prices(self):
        PriceHighlight.objects.all().delete()
        for i, row in enumerate(static_data.PRICE_HIGHLIGHTS):
            PriceHighlight.objects.create(
                title=row['title'],
                price=row['price'],
                note=row.get('note', ''),
                link_slug=row.get('link', ''),
                badge=row.get('badge', ''),
                order=i,
            )

        for i, group in enumerate(static_data.PRICE_GROUPS):
            g, _ = PriceGroup.objects.update_or_create(
                group_id=group['id'],
                defaults={
                    'title': group['title'],
                    'link_slug': group.get('link', ''),
                    'order': i,
                    'is_active': True,
                },
            )
            g.items.all().delete()
            for j, item in enumerate(group.get('items', [])):
                PriceItem.objects.create(
                    group=g,
                    title=item['title'],
                    note=item.get('note', ''),
                    price=item['price'],
                    priced=item.get('priced', True),
                    promo=item.get('promo', False),
                    keywords=item.get('keywords', ''),
                    order=j,
                )

    def _seed_reviews(self):
        ReviewPlatform.objects.all().delete()
        for i, row in enumerate(static_data.REVIEWS_PLATFORMS):
            ReviewPlatform.objects.create(
                name=row['name'],
                score=row.get('score', ''),
                count=row.get('count', ''),
                note=row.get('note', ''),
                url=row.get('url', ''),
                icon=row.get('icon', ''),
                order=i,
            )

        ReviewQuote.objects.all().delete()
        for i, row in enumerate(static_data.REVIEW_QUOTES):
            ReviewQuote.objects.create(
                text=row['text'],
                author=row['author'],
                order=i,
            )

    def _seed_faq(self):
        FAQItem.objects.all().delete()
        for i, row in enumerate(static_data.FAQ):
            FAQItem.objects.create(
                question=row['question'],
                answer=row['answer'],
                order=i,
            )

    def _seed_documents(self):
        alias_map = {}
        for alias, slug in static_docs.DOCUMENT_ALIASES.items():
            alias_map.setdefault(slug, []).append(alias)

        for i, row in enumerate(static_docs.DOCUMENTS_INDEX):
            page = static_docs.DOCUMENT_PAGES.get(row['slug'], {})
            DocumentPage.objects.update_or_create(
                slug=row['slug'],
                defaults={
                    'title': row['title'],
                    'short': row.get('short', ''),
                    'eyebrow': page.get('eyebrow', 'Документы'),
                    'lead': page.get('lead', ''),
                    'sections': page.get('sections', []),
                    'aliases': ', '.join(alias_map.get(row['slug'], [])),
                    'order': i,
                    'is_active': True,
                },
            )

    def _seed_blog(self):
        for i, row in enumerate(static_docs.BLOG_POSTS):
            BlogPost.objects.update_or_create(
                slug=row.get('slug', f'post-{i}'),
                defaults={
                    'title': row['title'],
                    'excerpt': row.get('excerpt', row.get('short', '')),
                    'body': row.get('body', row.get('text', '')),
                    'is_published': True,
                    'order': i,
                },
            )
