import json
import re
from pathlib import Path

from django.conf import settings
from django.http import Http404, JsonResponse
from django.utils import timezone
from django.views import View
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.generic import TemplateView
from django.utils.decorators import method_decorator

from clinic import content
from clinic.models import Booking


class ContextMixin:
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['clinic'] = content.get_clinic()
        ctx['contacts'] = content.get_contacts()
        ctx['services_nav'] = content.get_services_index()
        ctx['docs_nav'] = content.get_documents_index()
        return ctx


class HomeView(ContextMixin, TemplateView):
    template_name = 'clinic/home.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'stats': content.get_home_stats(),
            'promo': content.get_promo(),
            'values': content.get_values(),
            'diagnostic': content.get_diagnostic(),
            'doctors_preview': content.get_doctors(limit=3),
            'services_preview': content.get_services_index(limit=3),
            'situations': content.get_situations(limit=3),
        })
        return ctx


class AboutView(ContextMixin, TemplateView):
    template_name = 'clinic/about.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['about_features'] = content.get_about_features()
        ctx['values'] = content.get_values()
        return ctx


class DoctorsView(ContextMixin, TemplateView):
    template_name = 'clinic/doctors.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['doctors'] = content.get_doctors()
        return ctx


class DoctorDetailView(ContextMixin, TemplateView):
    template_name = 'clinic/doctor_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        doctor = content.get_doctor(kwargs['slug'])
        if not doctor:
            raise Http404('Врач не найден')
        ctx['doctor'] = doctor
        ctx['doctors'] = content.get_doctors()
        return ctx


class ServicesView(ContextMixin, TemplateView):
    template_name = 'clinic/services.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['groups'] = content.get_service_groups()
        ctx['services'] = content.get_services_index()
        ctx['situations'] = content.get_situations()
        ctx['promo'] = content.get_promo()
        return ctx


class ServiceDetailView(ContextMixin, TemplateView):
    template_name = 'clinic/service_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        slug = kwargs['slug']
        page = content.get_service_page(slug)
        if not page:
            raise Http404('Услуга не найдена')
        direction = next((s for s in content.get_services_index() if s['slug'] == slug), None)
        ctx['page'] = page
        ctx['slug'] = slug
        ctx['direction'] = direction
        ctx['related'] = content.get_related_services(slug)
        ctx['services'] = content.get_services_index()
        return ctx


class PricesView(ContextMixin, TemplateView):
    template_name = 'clinic/prices.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['intro'] = content.get_prices_intro()
        ctx['highlights'] = content.get_price_highlights()
        ctx['groups'] = content.get_price_groups()
        ctx['filters'] = content.get_price_filters()
        ctx['items'] = content.get_price_items()
        ctx['diagnostic'] = content.get_diagnostic()
        ctx['promo'] = content.get_promo()
        return ctx


class ReviewsView(ContextMixin, TemplateView):
    template_name = 'clinic/reviews.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['platforms'] = content.get_review_platforms()
        ctx['quotes'] = content.get_review_quotes()
        return ctx


class DocumentsView(ContextMixin, TemplateView):
    template_name = 'clinic/documents.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['documents'] = content.get_documents_index()
        return ctx


class DocumentDetailView(ContextMixin, TemplateView):
    template_name = 'clinic/document_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        slug = kwargs['slug']
        page = content.get_document(slug)
        if not page:
            raise Http404('Документ не найден')
        ctx['page'] = page
        ctx['slug'] = slug
        ctx['documents'] = content.get_documents_index()
        return ctx


class DocumentAliasView(DocumentDetailView):
    """Короткие URL как на vershinastr.ru (/gosgaranty, /nalog, …)."""

    def get_context_data(self, **kwargs):
        alias = kwargs.get('alias')
        slug = content.get_document_alias(alias)
        if not slug:
            raise Http404('Документ не найден')
        kwargs = {**kwargs, 'slug': slug}
        return super().get_context_data(**kwargs)


class BlogView(ContextMixin, TemplateView):
    template_name = 'clinic/blog.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['intro'] = content.get_blog_intro()
        ctx['posts'] = content.get_blog_posts()
        return ctx


@method_decorator(ensure_csrf_cookie, name='dispatch')
class ContactsView(ContextMixin, TemplateView):
    template_name = 'clinic/contacts.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['faq'] = content.get_faq()
        ctx['diagnostic'] = content.get_diagnostic()
        ctx['map_embed'] = content.get_map_embed()
        return ctx


class BookingCreateView(View):
    """Приём заявок на запись: ФИО + телефон + согласие."""

    phone_re = re.compile(r'\D+')

    def post(self, request, *args, **kwargs):
        try:
            payload = json.loads(request.body.decode('utf-8') or '{}')
        except json.JSONDecodeError:
            payload = request.POST

        name = str(payload.get('name') or '').strip()
        phone = str(payload.get('phone') or '').strip()
        consent = payload.get('consent') in (True, 'true', '1', 1, 'on')

        if len(name) < 2:
            return JsonResponse({'error': 'Укажите ФИО.'}, status=400)

        digits = self.phone_re.sub('', phone)
        if digits.startswith('8') and len(digits) == 11:
            digits = f'7{digits[1:]}'
        if not digits.startswith('7') or len(digits) != 11:
            return JsonResponse({'error': 'Укажите корректный номер телефона.'}, status=400)

        if not consent:
            return JsonResponse(
                {'error': 'Нужно согласие на обработку персональных данных.'},
                status=400,
            )

        phone_fmt = f'+{digits}'
        source = request.META.get('HTTP_REFERER', '')

        Booking.objects.create(
            name=name,
            phone=phone_fmt,
            consent=True,
            source=source,
        )

        # Дублируем в файл на случай бэкапа
        entry = {
            'created_at': timezone.now().isoformat(),
            'name': name,
            'phone': phone_fmt,
            'consent': True,
            'source': source,
        }
        log_dir = Path(settings.BASE_DIR) / 'data'
        log_dir.mkdir(exist_ok=True)
        log_file = log_dir / 'bookings.jsonl'
        with log_file.open('a', encoding='utf-8') as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + '\n')

        return JsonResponse({
            'ok': True,
            'message': (
                f'{name}, спасибо! Заявка принята. '
                'Администратор перезвонит по номеру '
                f'{phone_fmt} в рабочее время.'
            ),
        })
