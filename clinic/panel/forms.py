from django import forms
from django.contrib.auth.forms import AuthenticationForm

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


class PanelLoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Логин',
        widget=forms.TextInput(attrs={'placeholder': 'Логин', 'autocomplete': 'username'}),
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'placeholder': 'Пароль', 'autocomplete': 'current-password'}),
    )


class SiteSettingsForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        exclude = ('created_at', 'updated_at')
        widgets = {
            'lead': forms.Textarea(attrs={'rows': 4}),
            'about_extra': forms.Textarea(attrs={'rows': 4}),
            'hours': forms.Textarea(attrs={'rows': 3}),
            'legal': forms.Textarea(attrs={'rows': 2}),
            'legal_address': forms.Textarea(attrs={'rows': 2}),
            'license_text': forms.Textarea(attrs={'rows': 2}),
            'map_embed': forms.Textarea(attrs={'rows': 3}),
            'prices_intro': forms.Textarea(attrs={'rows': 3}),
        }


class PromoForm(forms.ModelForm):
    class Meta:
        model = Promo
        fields = ('title', 'brand', 'price', 'badge', 'items', 'is_active')
        widgets = {'items': forms.Textarea(attrs={'rows': 6})}


class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = (
            'slug', 'name', 'role', 'photo', 'photo_path', 'tags', 'bio', 'since',
            'education', 'courses', 'order', 'is_active',
        )
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
            'education': forms.Textarea(attrs={'rows': 4}),
            'courses': forms.Textarea(attrs={'rows': 5}),
        }


class ServiceDirectionForm(forms.ModelForm):
    class Meta:
        model = ServiceDirection
        fields = (
            'slug', 'title', 'short', 'price_note', 'keywords', 'category',
            'order', 'is_active', 'page_title', 'eyebrow', 'lead',
            'signs_title', 'signs', 'danger_title', 'danger_text', 'steps_title',
        )
        widgets = {
            'short': forms.Textarea(attrs={'rows': 2}),
            'lead': forms.Textarea(attrs={'rows': 3}),
            'signs': forms.Textarea(attrs={'rows': 6}),
            'danger_text': forms.Textarea(attrs={'rows': 3}),
        }


class ServiceCatalogItemForm(forms.ModelForm):
    class Meta:
        model = ServiceCatalogItem
        fields = (
            'direction', 'item_id', 'title', 'desc', 'price', 'tags',
            'keywords', 'order', 'is_active',
        )
        widgets = {'desc': forms.Textarea(attrs={'rows': 3})}


class ServiceStepForm(forms.ModelForm):
    class Meta:
        model = ServiceStep
        fields = ('direction', 'title', 'text', 'order')
        widgets = {'text': forms.Textarea(attrs={'rows': 2})}


class ServiceFAQForm(forms.ModelForm):
    class Meta:
        model = ServiceFAQ
        fields = ('direction', 'question', 'answer', 'order')
        widgets = {'answer': forms.Textarea(attrs={'rows': 3})}


class PriceGroupForm(forms.ModelForm):
    class Meta:
        model = PriceGroup
        fields = ('group_id', 'title', 'link_slug', 'order', 'is_active')


class PriceItemForm(forms.ModelForm):
    class Meta:
        model = PriceItem
        fields = (
            'group', 'title', 'note', 'price', 'priced', 'promo',
            'keywords', 'order', 'is_active',
        )


class PriceHighlightForm(forms.ModelForm):
    class Meta:
        model = PriceHighlight
        fields = ('title', 'price', 'note', 'link_slug', 'badge', 'order', 'is_active')


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ('status', 'note')
        widgets = {'note': forms.Textarea(attrs={'rows': 3})}


class FAQItemForm(forms.ModelForm):
    class Meta:
        model = FAQItem
        fields = ('question', 'answer', 'order', 'is_active')
        widgets = {'answer': forms.Textarea(attrs={'rows': 4})}


class ReviewPlatformForm(forms.ModelForm):
    class Meta:
        model = ReviewPlatform
        fields = ('name', 'score', 'count', 'note', 'url', 'icon', 'order', 'is_active')
        widgets = {'note': forms.Textarea(attrs={'rows': 2})}


class ReviewQuoteForm(forms.ModelForm):
    class Meta:
        model = ReviewQuote
        fields = ('text', 'author', 'order', 'is_active')
        widgets = {'text': forms.Textarea(attrs={'rows': 4})}


class SituationForm(forms.ModelForm):
    class Meta:
        model = Situation
        fields = ('title', 'items', 'link_slug', 'order', 'is_active')
        widgets = {'items': forms.Textarea(attrs={'rows': 5})}


class HomeStatForm(forms.ModelForm):
    class Meta:
        model = HomeStat
        fields = ('value', 'label', 'order')


class ValueCardForm(forms.ModelForm):
    class Meta:
        model = ValueCard
        fields = ('num', 'title', 'text', 'order')
        widgets = {'text': forms.Textarea(attrs={'rows': 3})}


class AboutFeatureForm(forms.ModelForm):
    class Meta:
        model = AboutFeature
        fields = ('title', 'text', 'order')
        widgets = {'text': forms.Textarea(attrs={'rows': 3})}


class DiagnosticBlockForm(forms.ModelForm):
    class Meta:
        model = DiagnosticBlock
        fields = ('title', 'text', 'includes')
        widgets = {
            'text': forms.Textarea(attrs={'rows': 4}),
            'includes': forms.Textarea(attrs={'rows': 5}),
        }


class DocumentPageForm(forms.ModelForm):
    class Meta:
        model = DocumentPage
        fields = (
            'slug', 'title', 'short', 'eyebrow', 'lead', 'sections',
            'aliases', 'order', 'is_active',
        )
        widgets = {
            'short': forms.Textarea(attrs={'rows': 2}),
            'lead': forms.Textarea(attrs={'rows': 3}),
            'sections': forms.Textarea(attrs={'rows': 12}),
        }

    def clean_sections(self):
        value = self.cleaned_data.get('sections')
        if isinstance(value, str):
            import json
            try:
                value = json.loads(value) if value.strip() else []
            except json.JSONDecodeError as exc:
                raise forms.ValidationError(f'Некорректный JSON: {exc}') from exc
        return value or []


class BlogPostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = (
            'slug', 'title', 'excerpt', 'body', 'published_at',
            'is_published', 'order',
        )
        widgets = {
            'excerpt': forms.Textarea(attrs={'rows': 3}),
            'body': forms.Textarea(attrs={'rows': 10}),
            'published_at': forms.DateInput(attrs={'type': 'date'}),
        }
