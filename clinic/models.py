from django.db import models


class TimeStamped(models.Model):
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)

    class Meta:
        abstract = True


class SiteSettings(TimeStamped):
    """Основные настройки клиники (одна запись)."""

    name = models.CharField('Название', max_length=120, default='Вершина')
    tagline = models.CharField('Подзаголовок', max_length=200, blank=True, default='семейная стоматология')
    slogan = models.CharField('Слоган', max_length=200, blank=True, default='Спокойно, как дома')
    lead = models.TextField('Короткий текст о клинике', blank=True)
    hero_title = models.CharField('Заголовок на главной', max_length=200, blank=True)
    hero_subtitle = models.CharField('Подзаголовок на главной', max_length=200, blank=True)
    about_extra = models.TextField('Доп. текст «О клинике»', blank=True)

    address = models.CharField('Адрес', max_length=300, blank=True)
    address_note = models.CharField('Примечание к адресу', max_length=200, blank=True)
    phone_label = models.CharField('Телефон (как показывать)', max_length=64, blank=True)
    phone_tel = models.CharField('Телефон для звонка', max_length=32, blank=True)
    email = models.EmailField('Email', blank=True)
    whatsapp = models.URLField('WhatsApp', blank=True)
    telegram = models.URLField('Telegram', blank=True)
    vk = models.URLField('VK', blank=True)
    hours = models.TextField('Часы работы', blank=True, help_text='По одной строке на режим')
    legal = models.TextField('Реквизиты коротко', blank=True)
    legal_address = models.TextField('Юридический адрес', blank=True)
    director = models.CharField('Директор', max_length=200, blank=True)
    license_text = models.TextField('Лицензия', blank=True)
    map_embed = models.TextField('Ссылка на карту (iframe src)', blank=True)
    prices_intro = models.TextField('Вступление к прайсу', blank=True)

    class Meta:
        verbose_name = 'Настройки сайта'
        verbose_name_plural = 'Настройки сайта'

    def __str__(self):
        return self.name or 'Настройки сайта'

    def hours_list(self):
        return [line.strip() for line in self.hours.splitlines() if line.strip()]

    @classmethod
    def load(cls):
        obj = cls.objects.order_by('id').first()
        if obj:
            return obj
        return cls.objects.create()


class Promo(TimeStamped):
    title = models.CharField('Заголовок', max_length=200)
    brand = models.CharField('Бренд / подпись', max_length=200, blank=True)
    price = models.CharField('Цена', max_length=64)
    badge = models.CharField('Бейдж', max_length=200, blank=True)
    items = models.TextField('Что входит', help_text='По одному пункту на строку')
    is_active = models.BooleanField('Активна', default=True)

    class Meta:
        verbose_name = 'Акция'
        verbose_name_plural = 'Акции'

    def __str__(self):
        return self.title

    def items_list(self):
        return [line.strip() for line in self.items.splitlines() if line.strip()]


class HomeStat(models.Model):
    value = models.CharField('Значение', max_length=32)
    label = models.CharField('Подпись', max_length=120)
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Цифра на главной'
        verbose_name_plural = 'Цифры на главной'

    def __str__(self):
        return f'{self.value} — {self.label}'


class ValueCard(models.Model):
    num = models.CharField('Номер', max_length=8, blank=True)
    title = models.CharField('Заголовок', max_length=200)
    text = models.TextField('Текст')
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Ценность'
        verbose_name_plural = 'Ценности клиники'

    def __str__(self):
        return self.title


class AboutFeature(models.Model):
    title = models.CharField('Заголовок', max_length=200)
    text = models.TextField('Текст')
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Особенность клиники'
        verbose_name_plural = 'Особенности клиники'

    def __str__(self):
        return self.title


class DiagnosticBlock(TimeStamped):
    title = models.CharField('Заголовок', max_length=200)
    text = models.TextField('Текст')
    includes = models.TextField('Что входит', help_text='По одному пункту на строку')

    class Meta:
        verbose_name = 'Блок диагностики'
        verbose_name_plural = 'Блок диагностики'

    def __str__(self):
        return self.title

    def includes_list(self):
        return [line.strip() for line in self.includes.splitlines() if line.strip()]


class Situation(models.Model):
    title = models.CharField('Заголовок', max_length=200)
    items = models.TextField('Пункты', help_text='По одному на строку')
    link_slug = models.SlugField('Ссылка на направление', max_length=64)
    order = models.PositiveIntegerField('Порядок', default=0)
    is_active = models.BooleanField('Показывать', default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Ситуация'
        verbose_name_plural = 'Ситуации («что беспокоит»)'

    def __str__(self):
        return self.title

    def items_list(self):
        return [line.strip() for line in self.items.splitlines() if line.strip()]


class Doctor(TimeStamped):
    slug = models.SlugField('URL', unique=True)
    name = models.CharField('ФИО', max_length=200)
    role = models.CharField('Специализация', max_length=200)
    photo = models.ImageField('Фото', upload_to='doctors/', blank=True)
    photo_path = models.CharField(
        'Путь к фото (static/media)',
        max_length=255,
        blank=True,
        help_text='Например: doctors/usmanov.jpg — если файл уже в media/',
    )
    tags = models.CharField('Теги', max_length=300, blank=True, help_text='Через запятую')
    bio = models.TextField('Кратко', blank=True)
    since = models.CharField('С какого года', max_length=16, blank=True)
    education = models.TextField('Образование', blank=True, help_text='По одной строке')
    courses = models.TextField('Курсы', blank=True, help_text='По одной строке')
    order = models.PositiveIntegerField('Порядок', default=0)
    is_active = models.BooleanField('Показывать', default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Врач'
        verbose_name_plural = 'Врачи'

    def __str__(self):
        return self.name

    def tags_list(self):
        return [t.strip() for t in self.tags.split(',') if t.strip()]

    def education_list(self):
        return [line.strip() for line in self.education.splitlines() if line.strip()]

    def courses_list(self):
        return [line.strip() for line in self.courses.splitlines() if line.strip()]

    def photo_rel(self):
        if self.photo:
            return self.photo.name
        return self.photo_path


class ServiceDirection(TimeStamped):
    slug = models.SlugField('URL', unique=True)
    title = models.CharField('Название в каталоге', max_length=200)
    short = models.TextField('Краткое описание', blank=True)
    price_note = models.CharField('Ценовой акцент', max_length=200, blank=True)
    keywords = models.CharField('Ключевые слова для поиска', max_length=400, blank=True)
    category = models.CharField('Категория', max_length=64, blank=True)
    order = models.PositiveIntegerField('Порядок', default=0)
    is_active = models.BooleanField('Показывать', default=True)

    page_title = models.CharField('Заголовок страницы', max_length=200, blank=True)
    eyebrow = models.CharField('Надзаголовок', max_length=120, blank=True)
    lead = models.TextField('Лид страницы', blank=True)
    signs_title = models.CharField('Заголовок ориентиров', max_length=200, blank=True)
    signs = models.TextField('Ориентиры', blank=True, help_text='По одному на строку')
    danger_title = models.CharField('Заголовок важного блока', max_length=200, blank=True)
    danger_text = models.TextField('Текст важного блока', blank=True)
    steps_title = models.CharField('Заголовок процесса', max_length=200, blank=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Направление услуг'
        verbose_name_plural = 'Направления услуг'

    def __str__(self):
        return self.title

    def signs_list(self):
        return [line.strip() for line in self.signs.splitlines() if line.strip()]


class ServiceCatalogItem(models.Model):
    direction = models.ForeignKey(
        ServiceDirection,
        on_delete=models.CASCADE,
        related_name='catalog_items',
        verbose_name='Направление',
    )
    item_id = models.SlugField('ID услуги', max_length=64)
    title = models.CharField('Название', max_length=200)
    desc = models.TextField('Описание', blank=True)
    price = models.CharField('Цена', max_length=64, blank=True)
    tags = models.CharField('Теги', max_length=300, blank=True, help_text='Через запятую')
    keywords = models.CharField('Ключевые слова', max_length=400, blank=True)
    order = models.PositiveIntegerField('Порядок', default=0)
    is_active = models.BooleanField('Показывать', default=True)

    class Meta:
        ordering = ['order', 'id']
        unique_together = [('direction', 'item_id')]
        verbose_name = 'Конкретная услуга'
        verbose_name_plural = 'Конкретные услуги'

    def __str__(self):
        return self.title

    def tags_list(self):
        return [t.strip() for t in self.tags.split(',') if t.strip()]


class ServiceStep(models.Model):
    direction = models.ForeignKey(
        ServiceDirection,
        on_delete=models.CASCADE,
        related_name='steps',
        verbose_name='Направление',
    )
    title = models.CharField('Шаг', max_length=200)
    text = models.TextField('Описание', blank=True)
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Шаг приёма'
        verbose_name_plural = 'Шаги приёма'

    def __str__(self):
        return self.title


class ServiceFAQ(models.Model):
    direction = models.ForeignKey(
        ServiceDirection,
        on_delete=models.CASCADE,
        related_name='faqs',
        verbose_name='Направление',
    )
    question = models.CharField('Вопрос', max_length=300)
    answer = models.TextField('Ответ')
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'FAQ направления'
        verbose_name_plural = 'FAQ направлений'

    def __str__(self):
        return self.question


class PriceGroup(models.Model):
    group_id = models.SlugField('ID группы', unique=True)
    title = models.CharField('Название', max_length=200)
    link_slug = models.SlugField('Ссылка на направление', max_length=64, blank=True)
    order = models.PositiveIntegerField('Порядок', default=0)
    is_active = models.BooleanField('Показывать', default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Группа прайса'
        verbose_name_plural = 'Прайс: группы'

    def __str__(self):
        return self.title


class PriceItem(models.Model):
    group = models.ForeignKey(
        PriceGroup,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='Группа',
    )
    title = models.CharField('Услуга', max_length=200)
    note = models.CharField('Пояснение', max_length=300, blank=True)
    price = models.CharField('Цена', max_length=64)
    priced = models.BooleanField('Есть числовая цена', default=True)
    promo = models.BooleanField('Акция', default=False)
    keywords = models.CharField('Ключевые слова', max_length=400, blank=True)
    order = models.PositiveIntegerField('Порядок', default=0)
    is_active = models.BooleanField('Показывать', default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Позиция прайса'
        verbose_name_plural = 'Прайс: позиции'

    def __str__(self):
        return f'{self.title} — {self.price}'


class PriceHighlight(models.Model):
    title = models.CharField('Название', max_length=200)
    price = models.CharField('Цена', max_length=64)
    note = models.CharField('Пояснение', max_length=300, blank=True)
    link_slug = models.SlugField('Ссылка на направление', max_length=64, blank=True)
    badge = models.CharField('Бейдж', max_length=64, blank=True)
    order = models.PositiveIntegerField('Порядок', default=0)
    is_active = models.BooleanField('Показывать', default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Якорь цены'
        verbose_name_plural = 'Прайс: якоря'

    def __str__(self):
        return f'{self.title} — {self.price}'


class ReviewPlatform(models.Model):
    name = models.CharField('Площадка', max_length=120)
    score = models.CharField('Оценка', max_length=16, blank=True)
    count = models.CharField('Подпись', max_length=120, blank=True)
    note = models.TextField('Заметка', blank=True)
    url = models.CharField('Ссылка', max_length=300, blank=True)
    icon = models.CharField('Иконка (static path)', max_length=255, blank=True)
    order = models.PositiveIntegerField('Порядок', default=0)
    is_active = models.BooleanField('Показывать', default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Площадка отзывов'
        verbose_name_plural = 'Отзывы: площадки'

    def __str__(self):
        return self.name


class ReviewQuote(models.Model):
    text = models.TextField('Текст отзыва')
    author = models.CharField('Автор', max_length=200)
    order = models.PositiveIntegerField('Порядок', default=0)
    is_active = models.BooleanField('Показывать', default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Цитата отзыва'
        verbose_name_plural = 'Отзывы: цитаты'

    def __str__(self):
        return self.author


class FAQItem(models.Model):
    question = models.CharField('Вопрос', max_length=300)
    answer = models.TextField('Ответ')
    order = models.PositiveIntegerField('Порядок', default=0)
    is_active = models.BooleanField('Показывать', default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Общий FAQ'
        verbose_name_plural = 'FAQ (контакты / общие)'

    def __str__(self):
        return self.question


class DocumentPage(TimeStamped):
    slug = models.SlugField('URL', unique=True)
    title = models.CharField('Заголовок', max_length=200)
    short = models.CharField('Кратко в списке', max_length=300, blank=True)
    eyebrow = models.CharField('Надзаголовок', max_length=120, blank=True, default='Документы')
    lead = models.TextField('Лид', blank=True)
    sections = models.JSONField('Секции', default=list, blank=True)
    aliases = models.CharField(
        'Короткие URL',
        max_length=200,
        blank=True,
        help_text='Через запятую, например: gosgaranty, nalog',
    )
    order = models.PositiveIntegerField('Порядок', default=0)
    is_active = models.BooleanField('Показывать', default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Документ'
        verbose_name_plural = 'Документы'

    def __str__(self):
        return self.title

    def aliases_list(self):
        return [a.strip() for a in self.aliases.split(',') if a.strip()]


class BlogPost(TimeStamped):
    slug = models.SlugField('URL', unique=True)
    title = models.CharField('Заголовок', max_length=200)
    excerpt = models.TextField('Кратко', blank=True)
    body = models.TextField('Текст', blank=True)
    published_at = models.DateField('Дата', null=True, blank=True)
    is_published = models.BooleanField('Опубликован', default=True)
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', '-published_at', 'id']
        verbose_name = 'Запись блога'
        verbose_name_plural = 'Блог'

    def __str__(self):
        return self.title


class Booking(models.Model):
    STATUS_NEW = 'new'
    STATUS_DONE = 'done'
    STATUS_CANCELLED = 'cancelled'
    STATUS_CHOICES = [
        (STATUS_NEW, 'Новая'),
        (STATUS_DONE, 'Обработана'),
        (STATUS_CANCELLED, 'Отменена'),
    ]

    name = models.CharField('ФИО', max_length=200)
    phone = models.CharField('Телефон', max_length=32)
    consent = models.BooleanField('Согласие на ПДн', default=True)
    source = models.CharField('Источник', max_length=500, blank=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)
    note = models.TextField('Заметка администратора', blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Заявка на запись'
        verbose_name_plural = 'Заявки на запись'

    def __str__(self):
        return f'{self.name} · {self.phone}'
