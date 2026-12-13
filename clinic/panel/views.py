from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import (
    CreateView,
    DeleteView,
    ListView,
    TemplateView,
    UpdateView,
)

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
from clinic.panel.forms import (
    AboutFeatureForm,
    BlogPostForm,
    BookingForm,
    DiagnosticBlockForm,
    DocumentPageForm,
    DoctorForm,
    FAQItemForm,
    HomeStatForm,
    PanelLoginForm,
    PriceGroupForm,
    PriceHighlightForm,
    PriceItemForm,
    PromoForm,
    ReviewPlatformForm,
    ReviewQuoteForm,
    ServiceCatalogItemForm,
    ServiceDirectionForm,
    ServiceFAQForm,
    ServiceStepForm,
    SiteSettingsForm,
    SituationForm,
    ValueCardForm,
)


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = reverse_lazy('panel_login')

    def test_func(self):
        user = self.request.user
        return user.is_authenticated and (user.is_staff or user.is_superuser)

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            messages.error(self.request, 'Нет доступа к панели управления.')
            logout(self.request)
        return redirect('panel_login')


class PanelLoginView(View):
    template_name = 'panel/login.html'

    def get(self, request):
        if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
            return redirect('panel_dashboard')
        return render(request, self.template_name, {'form': PanelLoginForm()})

    def post(self, request):
        form = PanelLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if not (user.is_staff or user.is_superuser):
                messages.error(request, 'У этого пользователя нет доступа к панели.')
                return render(request, self.template_name, {'form': form})
            login(request, user)
            return redirect(request.GET.get('next') or 'panel_dashboard')
        return render(request, self.template_name, {'form': form})


class PanelLogoutView(View):
    def post(self, request):
        logout(request)
        return redirect('panel_login')

    def get(self, request):
        logout(request)
        return redirect('panel_login')


class DashboardView(StaffRequiredMixin, TemplateView):
    template_name = 'panel/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        bookings = Booking.objects.all()
        ctx.update({
            'new_bookings': bookings.filter(status=Booking.STATUS_NEW).count(),
            'bookings_total': bookings.count(),
            'recent_bookings': bookings[:8],
            'doctors_count': Doctor.objects.filter(is_active=True).count(),
            'services_count': ServiceCatalogItem.objects.filter(is_active=True).count(),
            'directions_count': ServiceDirection.objects.filter(is_active=True).count(),
            'nav': 'dashboard',
        })
        return ctx


class SettingsEditView(StaffRequiredMixin, UpdateView):
    template_name = 'panel/form.html'
    form_class = SiteSettingsForm
    success_url = reverse_lazy('panel_settings')

    def get_object(self, queryset=None):
        return SiteSettings.load()

    def form_valid(self, form):
        messages.success(self.request, 'Настройки сохранены.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'nav': 'settings',
            'page_title': 'Настройки сайта',
            'page_lead': 'Клиника, контакты, реквизиты и карта.',
        })
        return ctx


class PromoEditView(StaffRequiredMixin, UpdateView):
    template_name = 'panel/form.html'
    form_class = PromoForm
    success_url = reverse_lazy('panel_promo')

    def get_object(self, queryset=None):
        promo = Promo.objects.order_by('-updated_at').first()
        if promo:
            return promo
        return Promo.objects.create(
            title='Акция',
            price='0 ₽',
            items='',
            is_active=True,
        )

    def form_valid(self, form):
        messages.success(self.request, 'Акция сохранена.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'nav': 'promo',
            'page_title': 'Акция',
            'page_lead': 'Блок акции на главной и в услугах.',
        })
        return ctx


class DiagnosticEditView(StaffRequiredMixin, UpdateView):
    template_name = 'panel/form.html'
    form_class = DiagnosticBlockForm
    success_url = reverse_lazy('panel_diagnostic')

    def get_object(self, queryset=None):
        obj = DiagnosticBlock.objects.order_by('id').first()
        if obj:
            return obj
        return DiagnosticBlock.objects.create(
            title='Запишитесь на диагностику',
            text='',
            includes='',
        )

    def form_valid(self, form):
        messages.success(self.request, 'Блок диагностики сохранён.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'nav': 'diagnostic',
            'page_title': 'Блок диагностики',
            'page_lead': 'Текст призыва к диагностике.',
        })
        return ctx


# ——— Generic CRUD ———

class PanelListView(StaffRequiredMixin, ListView):
    template_name = 'panel/list.html'
    paginate_by = 40
    nav = ''
    page_title = ''
    page_lead = ''
    create_url_name = ''
    columns = ()
    row_fields = ()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'nav': self.nav,
            'page_title': self.page_title,
            'page_lead': self.page_lead,
            'create_url': reverse(self.create_url_name) if self.create_url_name else '',
            'columns': self.columns,
            'row_fields': self.row_fields,
            'edit_url_name': self.edit_url_name,
            'delete_url_name': getattr(self, 'delete_url_name', ''),
        })
        return ctx


class PanelCreateView(StaffRequiredMixin, CreateView):
    template_name = 'panel/form.html'
    nav = ''
    page_title = ''

    def form_valid(self, form):
        messages.success(self.request, 'Запись создана.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'nav': self.nav,
            'page_title': self.page_title,
            'page_lead': 'Новая запись',
        })
        return ctx


class PanelUpdateView(StaffRequiredMixin, UpdateView):
    template_name = 'panel/form.html'
    nav = ''
    page_title = ''

    def form_valid(self, form):
        messages.success(self.request, 'Изменения сохранены.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'nav': self.nav,
            'page_title': self.page_title,
            'page_lead': str(self.object),
            'delete_url': (
                reverse(self.delete_url_name, args=[self.object.pk])
                if getattr(self, 'delete_url_name', '')
                else ''
            ),
        })
        return ctx


class PanelDeleteView(StaffRequiredMixin, DeleteView):
    template_name = 'panel/confirm_delete.html'

    def form_valid(self, form):
        messages.success(self.request, 'Запись удалена.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'nav': getattr(self, 'nav', ''),
            'page_title': 'Удалить запись',
        })
        return ctx


# Bookings

class BookingListView(StaffRequiredMixin, ListView):
    template_name = 'panel/bookings.html'
    model = Booking
    paginate_by = 30
    context_object_name = 'bookings'

    def get_queryset(self):
        qs = Booking.objects.all()
        status = self.request.GET.get('status')
        if status in {Booking.STATUS_NEW, Booking.STATUS_DONE, Booking.STATUS_CANCELLED}:
            qs = qs.filter(status=status)
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(phone__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'nav': 'bookings',
            'page_title': 'Заявки на запись',
            'status': self.request.GET.get('status', ''),
            'q': self.request.GET.get('q', ''),
            'counts': Booking.objects.aggregate(
                all=Count('id'),
                new=Count('id', filter=Q(status=Booking.STATUS_NEW)),
                done=Count('id', filter=Q(status=Booking.STATUS_DONE)),
            ),
        })
        return ctx


class BookingUpdateView(PanelUpdateView):
    model = Booking
    form_class = BookingForm
    success_url = reverse_lazy('panel_bookings')
    nav = 'bookings'
    page_title = 'Заявка'
    delete_url_name = 'panel_booking_delete'


class BookingDeleteView(PanelDeleteView):
    model = Booking
    success_url = reverse_lazy('panel_bookings')
    nav = 'bookings'


class BookingStatusView(StaffRequiredMixin, View):
    def post(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk)
        status = request.POST.get('status')
        if status in {Booking.STATUS_NEW, Booking.STATUS_DONE, Booking.STATUS_CANCELLED}:
            booking.status = status
            booking.save(update_fields=['status'])
            messages.success(request, 'Статус обновлён.')
        return redirect(request.POST.get('next') or 'panel_bookings')


# Doctors

class DoctorListView(PanelListView):
    model = Doctor
    nav = 'doctors'
    page_title = 'Врачи'
    page_lead = 'Команда клиники'
    create_url_name = 'panel_doctor_create'
    edit_url_name = 'panel_doctor_edit'
    delete_url_name = 'panel_doctor_delete'
    columns = ('ФИО', 'Специализация', 'Порядок', 'Активен')
    row_fields = ('name', 'role', 'order', 'is_active')


class DoctorCreateView(PanelCreateView):
    model = Doctor
    form_class = DoctorForm
    success_url = reverse_lazy('panel_doctors')
    nav = 'doctors'
    page_title = 'Новый врач'


class DoctorUpdateView(PanelUpdateView):
    model = Doctor
    form_class = DoctorForm
    success_url = reverse_lazy('panel_doctors')
    nav = 'doctors'
    page_title = 'Редактировать врача'
    delete_url_name = 'panel_doctor_delete'


class DoctorDeleteView(PanelDeleteView):
    model = Doctor
    success_url = reverse_lazy('panel_doctors')
    nav = 'doctors'


# Services

class DirectionListView(PanelListView):
    model = ServiceDirection
    nav = 'directions'
    page_title = 'Направления'
    page_lead = 'Разделы каталога услуг'
    create_url_name = 'panel_direction_create'
    edit_url_name = 'panel_direction_edit'
    delete_url_name = 'panel_direction_delete'
    columns = ('Название', 'URL', 'Порядок', 'Активно')
    row_fields = ('title', 'slug', 'order', 'is_active')


class DirectionCreateView(PanelCreateView):
    model = ServiceDirection
    form_class = ServiceDirectionForm
    success_url = reverse_lazy('panel_directions')
    nav = 'directions'
    page_title = 'Новое направление'


class DirectionUpdateView(PanelUpdateView):
    model = ServiceDirection
    form_class = ServiceDirectionForm
    success_url = reverse_lazy('panel_directions')
    nav = 'directions'
    page_title = 'Направление'
    delete_url_name = 'panel_direction_delete'


class DirectionDeleteView(PanelDeleteView):
    model = ServiceDirection
    success_url = reverse_lazy('panel_directions')
    nav = 'directions'


class CatalogItemListView(PanelListView):
    model = ServiceCatalogItem
    nav = 'catalog'
    page_title = 'Конкретные услуги'
    page_lead = 'Услуги внутри направлений'
    create_url_name = 'panel_catalog_create'
    edit_url_name = 'panel_catalog_edit'
    delete_url_name = 'panel_catalog_delete'
    columns = ('Услуга', 'Направление', 'Цена', 'Активна')
    row_fields = ('title', 'direction', 'price', 'is_active')

    def get_queryset(self):
        return ServiceCatalogItem.objects.select_related('direction')


class CatalogItemCreateView(PanelCreateView):
    model = ServiceCatalogItem
    form_class = ServiceCatalogItemForm
    success_url = reverse_lazy('panel_catalog')
    nav = 'catalog'
    page_title = 'Новая услуга'


class CatalogItemUpdateView(PanelUpdateView):
    model = ServiceCatalogItem
    form_class = ServiceCatalogItemForm
    success_url = reverse_lazy('panel_catalog')
    nav = 'catalog'
    page_title = 'Услуга'
    delete_url_name = 'panel_catalog_delete'


class CatalogItemDeleteView(PanelDeleteView):
    model = ServiceCatalogItem
    success_url = reverse_lazy('panel_catalog')
    nav = 'catalog'


class StepListView(PanelListView):
    model = ServiceStep
    nav = 'steps'
    page_title = 'Шаги приёма'
    create_url_name = 'panel_step_create'
    edit_url_name = 'panel_step_edit'
    delete_url_name = 'panel_step_delete'
    columns = ('Шаг', 'Направление', 'Порядок')
    row_fields = ('title', 'direction', 'order')

    def get_queryset(self):
        return ServiceStep.objects.select_related('direction')


class StepCreateView(PanelCreateView):
    model = ServiceStep
    form_class = ServiceStepForm
    success_url = reverse_lazy('panel_steps')
    nav = 'steps'
    page_title = 'Новый шаг'


class StepUpdateView(PanelUpdateView):
    model = ServiceStep
    form_class = ServiceStepForm
    success_url = reverse_lazy('panel_steps')
    nav = 'steps'
    page_title = 'Шаг'
    delete_url_name = 'panel_step_delete'


class StepDeleteView(PanelDeleteView):
    model = ServiceStep
    success_url = reverse_lazy('panel_steps')
    nav = 'steps'


class ServiceFAQListView(PanelListView):
    model = ServiceFAQ
    nav = 'service_faq'
    page_title = 'FAQ направлений'
    create_url_name = 'panel_service_faq_create'
    edit_url_name = 'panel_service_faq_edit'
    delete_url_name = 'panel_service_faq_delete'
    columns = ('Вопрос', 'Направление')
    row_fields = ('question', 'direction')

    def get_queryset(self):
        return ServiceFAQ.objects.select_related('direction')


class ServiceFAQCreateView(PanelCreateView):
    model = ServiceFAQ
    form_class = ServiceFAQForm
    success_url = reverse_lazy('panel_service_faq')
    nav = 'service_faq'
    page_title = 'Новый вопрос'


class ServiceFAQUpdateView(PanelUpdateView):
    model = ServiceFAQ
    form_class = ServiceFAQForm
    success_url = reverse_lazy('panel_service_faq')
    nav = 'service_faq'
    page_title = 'FAQ'
    delete_url_name = 'panel_service_faq_delete'


class ServiceFAQDeleteView(PanelDeleteView):
    model = ServiceFAQ
    success_url = reverse_lazy('panel_service_faq')
    nav = 'service_faq'


# Prices

class PriceGroupListView(PanelListView):
    model = PriceGroup
    nav = 'price_groups'
    page_title = 'Группы прайса'
    create_url_name = 'panel_price_group_create'
    edit_url_name = 'panel_price_group_edit'
    delete_url_name = 'panel_price_group_delete'
    columns = ('Группа', 'Ссылка', 'Порядок', 'Активна')
    row_fields = ('title', 'link_slug', 'order', 'is_active')


class PriceGroupCreateView(PanelCreateView):
    model = PriceGroup
    form_class = PriceGroupForm
    success_url = reverse_lazy('panel_price_groups')
    nav = 'price_groups'
    page_title = 'Новая группа'


class PriceGroupUpdateView(PanelUpdateView):
    model = PriceGroup
    form_class = PriceGroupForm
    success_url = reverse_lazy('panel_price_groups')
    nav = 'price_groups'
    page_title = 'Группа прайса'
    delete_url_name = 'panel_price_group_delete'


class PriceGroupDeleteView(PanelDeleteView):
    model = PriceGroup
    success_url = reverse_lazy('panel_price_groups')
    nav = 'price_groups'


class PriceItemListView(PanelListView):
    model = PriceItem
    nav = 'price_items'
    page_title = 'Позиции прайса'
    create_url_name = 'panel_price_item_create'
    edit_url_name = 'panel_price_item_edit'
    delete_url_name = 'panel_price_item_delete'
    columns = ('Услуга', 'Группа', 'Цена', 'Акция')
    row_fields = ('title', 'group', 'price', 'promo')

    def get_queryset(self):
        return PriceItem.objects.select_related('group')


class PriceItemCreateView(PanelCreateView):
    model = PriceItem
    form_class = PriceItemForm
    success_url = reverse_lazy('panel_price_items')
    nav = 'price_items'
    page_title = 'Новая позиция'


class PriceItemUpdateView(PanelUpdateView):
    model = PriceItem
    form_class = PriceItemForm
    success_url = reverse_lazy('panel_price_items')
    nav = 'price_items'
    page_title = 'Позиция прайса'
    delete_url_name = 'panel_price_item_delete'


class PriceItemDeleteView(PanelDeleteView):
    model = PriceItem
    success_url = reverse_lazy('panel_price_items')
    nav = 'price_items'


class PriceHighlightListView(PanelListView):
    model = PriceHighlight
    nav = 'price_highlights'
    page_title = 'Якоря цен'
    create_url_name = 'panel_price_highlight_create'
    edit_url_name = 'panel_price_highlight_edit'
    delete_url_name = 'panel_price_highlight_delete'
    columns = ('Название', 'Цена', 'Бейдж', 'Активен')
    row_fields = ('title', 'price', 'badge', 'is_active')


class PriceHighlightCreateView(PanelCreateView):
    model = PriceHighlight
    form_class = PriceHighlightForm
    success_url = reverse_lazy('panel_price_highlights')
    nav = 'price_highlights'
    page_title = 'Новый якорь'


class PriceHighlightUpdateView(PanelUpdateView):
    model = PriceHighlight
    form_class = PriceHighlightForm
    success_url = reverse_lazy('panel_price_highlights')
    nav = 'price_highlights'
    page_title = 'Якорь цены'
    delete_url_name = 'panel_price_highlight_delete'


class PriceHighlightDeleteView(PanelDeleteView):
    model = PriceHighlight
    success_url = reverse_lazy('panel_price_highlights')
    nav = 'price_highlights'


# Content blocks

class FAQListView(PanelListView):
    model = FAQItem
    nav = 'faq'
    page_title = 'Общий FAQ'
    create_url_name = 'panel_faq_create'
    edit_url_name = 'panel_faq_edit'
    delete_url_name = 'panel_faq_delete'
    columns = ('Вопрос', 'Порядок', 'Активен')
    row_fields = ('question', 'order', 'is_active')


class FAQCreateView(PanelCreateView):
    model = FAQItem
    form_class = FAQItemForm
    success_url = reverse_lazy('panel_faq')
    nav = 'faq'
    page_title = 'Новый вопрос'


class FAQUpdateView(PanelUpdateView):
    model = FAQItem
    form_class = FAQItemForm
    success_url = reverse_lazy('panel_faq')
    nav = 'faq'
    page_title = 'FAQ'
    delete_url_name = 'panel_faq_delete'


class FAQDeleteView(PanelDeleteView):
    model = FAQItem
    success_url = reverse_lazy('panel_faq')
    nav = 'faq'


class ReviewPlatformListView(PanelListView):
    model = ReviewPlatform
    nav = 'platforms'
    page_title = 'Площадки отзывов'
    create_url_name = 'panel_platform_create'
    edit_url_name = 'panel_platform_edit'
    delete_url_name = 'panel_platform_delete'
    columns = ('Площадка', 'Оценка', 'Активна')
    row_fields = ('name', 'score', 'is_active')


class ReviewPlatformCreateView(PanelCreateView):
    model = ReviewPlatform
    form_class = ReviewPlatformForm
    success_url = reverse_lazy('panel_platforms')
    nav = 'platforms'
    page_title = 'Новая площадка'


class ReviewPlatformUpdateView(PanelUpdateView):
    model = ReviewPlatform
    form_class = ReviewPlatformForm
    success_url = reverse_lazy('panel_platforms')
    nav = 'platforms'
    page_title = 'Площадка'
    delete_url_name = 'panel_platform_delete'


class ReviewPlatformDeleteView(PanelDeleteView):
    model = ReviewPlatform
    success_url = reverse_lazy('panel_platforms')
    nav = 'platforms'


class ReviewQuoteListView(PanelListView):
    model = ReviewQuote
    nav = 'quotes'
    page_title = 'Цитаты отзывов'
    create_url_name = 'panel_quote_create'
    edit_url_name = 'panel_quote_edit'
    delete_url_name = 'panel_quote_delete'
    columns = ('Автор', 'Активна')
    row_fields = ('author', 'is_active')


class ReviewQuoteCreateView(PanelCreateView):
    model = ReviewQuote
    form_class = ReviewQuoteForm
    success_url = reverse_lazy('panel_quotes')
    nav = 'quotes'
    page_title = 'Новая цитата'


class ReviewQuoteUpdateView(PanelUpdateView):
    model = ReviewQuote
    form_class = ReviewQuoteForm
    success_url = reverse_lazy('panel_quotes')
    nav = 'quotes'
    page_title = 'Цитата'
    delete_url_name = 'panel_quote_delete'


class ReviewQuoteDeleteView(PanelDeleteView):
    model = ReviewQuote
    success_url = reverse_lazy('panel_quotes')
    nav = 'quotes'


class SituationListView(PanelListView):
    model = Situation
    nav = 'situations'
    page_title = 'Ситуации'
    create_url_name = 'panel_situation_create'
    edit_url_name = 'panel_situation_edit'
    delete_url_name = 'panel_situation_delete'
    columns = ('Заголовок', 'Ссылка', 'Активна')
    row_fields = ('title', 'link_slug', 'is_active')


class SituationCreateView(PanelCreateView):
    model = Situation
    form_class = SituationForm
    success_url = reverse_lazy('panel_situations')
    nav = 'situations'
    page_title = 'Новая ситуация'


class SituationUpdateView(PanelUpdateView):
    model = Situation
    form_class = SituationForm
    success_url = reverse_lazy('panel_situations')
    nav = 'situations'
    page_title = 'Ситуация'
    delete_url_name = 'panel_situation_delete'


class SituationDeleteView(PanelDeleteView):
    model = Situation
    success_url = reverse_lazy('panel_situations')
    nav = 'situations'


class HomeStatListView(PanelListView):
    model = HomeStat
    nav = 'stats'
    page_title = 'Цифры на главной'
    create_url_name = 'panel_stat_create'
    edit_url_name = 'panel_stat_edit'
    delete_url_name = 'panel_stat_delete'
    columns = ('Значение', 'Подпись', 'Порядок')
    row_fields = ('value', 'label', 'order')


class HomeStatCreateView(PanelCreateView):
    model = HomeStat
    form_class = HomeStatForm
    success_url = reverse_lazy('panel_stats')
    nav = 'stats'
    page_title = 'Новая цифра'


class HomeStatUpdateView(PanelUpdateView):
    model = HomeStat
    form_class = HomeStatForm
    success_url = reverse_lazy('panel_stats')
    nav = 'stats'
    page_title = 'Цифра'
    delete_url_name = 'panel_stat_delete'


class HomeStatDeleteView(PanelDeleteView):
    model = HomeStat
    success_url = reverse_lazy('panel_stats')
    nav = 'stats'


class ValueListView(PanelListView):
    model = ValueCard
    nav = 'values'
    page_title = 'Ценности'
    create_url_name = 'panel_value_create'
    edit_url_name = 'panel_value_edit'
    delete_url_name = 'panel_value_delete'
    columns = ('Номер', 'Заголовок', 'Порядок')
    row_fields = ('num', 'title', 'order')


class ValueCreateView(PanelCreateView):
    model = ValueCard
    form_class = ValueCardForm
    success_url = reverse_lazy('panel_values')
    nav = 'values'
    page_title = 'Новая ценность'


class ValueUpdateView(PanelUpdateView):
    model = ValueCard
    form_class = ValueCardForm
    success_url = reverse_lazy('panel_values')
    nav = 'values'
    page_title = 'Ценность'
    delete_url_name = 'panel_value_delete'


class ValueDeleteView(PanelDeleteView):
    model = ValueCard
    success_url = reverse_lazy('panel_values')
    nav = 'values'


class AboutFeatureListView(PanelListView):
    model = AboutFeature
    nav = 'about_features'
    page_title = 'Особенности клиники'
    create_url_name = 'panel_about_feature_create'
    edit_url_name = 'panel_about_feature_edit'
    delete_url_name = 'panel_about_feature_delete'
    columns = ('Заголовок', 'Порядок')
    row_fields = ('title', 'order')


class AboutFeatureCreateView(PanelCreateView):
    model = AboutFeature
    form_class = AboutFeatureForm
    success_url = reverse_lazy('panel_about_features')
    nav = 'about_features'
    page_title = 'Новая особенность'


class AboutFeatureUpdateView(PanelUpdateView):
    model = AboutFeature
    form_class = AboutFeatureForm
    success_url = reverse_lazy('panel_about_features')
    nav = 'about_features'
    page_title = 'Особенность'
    delete_url_name = 'panel_about_feature_delete'


class AboutFeatureDeleteView(PanelDeleteView):
    model = AboutFeature
    success_url = reverse_lazy('panel_about_features')
    nav = 'about_features'


class DocumentListView(PanelListView):
    model = DocumentPage
    nav = 'documents'
    page_title = 'Документы'
    create_url_name = 'panel_document_create'
    edit_url_name = 'panel_document_edit'
    delete_url_name = 'panel_document_delete'
    columns = ('Документ', 'URL', 'Активен')
    row_fields = ('title', 'slug', 'is_active')


class DocumentCreateView(PanelCreateView):
    model = DocumentPage
    form_class = DocumentPageForm
    success_url = reverse_lazy('panel_documents')
    nav = 'documents'
    page_title = 'Новый документ'


class DocumentUpdateView(PanelUpdateView):
    model = DocumentPage
    form_class = DocumentPageForm
    success_url = reverse_lazy('panel_documents')
    nav = 'documents'
    page_title = 'Документ'
    delete_url_name = 'panel_document_delete'


class DocumentDeleteView(PanelDeleteView):
    model = DocumentPage
    success_url = reverse_lazy('panel_documents')
    nav = 'documents'


class BlogListView(PanelListView):
    model = BlogPost
    nav = 'blog'
    page_title = 'Блог'
    create_url_name = 'panel_blog_create'
    edit_url_name = 'panel_blog_edit'
    delete_url_name = 'panel_blog_delete'
    columns = ('Заголовок', 'Опубликован', 'Порядок')
    row_fields = ('title', 'is_published', 'order')


class BlogCreateView(PanelCreateView):
    model = BlogPost
    form_class = BlogPostForm
    success_url = reverse_lazy('panel_blog')
    nav = 'blog'
    page_title = 'Новая запись'


class BlogUpdateView(PanelUpdateView):
    model = BlogPost
    form_class = BlogPostForm
    success_url = reverse_lazy('panel_blog')
    nav = 'blog'
    page_title = 'Запись блога'
    delete_url_name = 'panel_blog_delete'


class BlogDeleteView(PanelDeleteView):
    model = BlogPost
    success_url = reverse_lazy('panel_blog')
    nav = 'blog'
