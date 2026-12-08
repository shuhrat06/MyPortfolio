
from django.contrib import admin
from django.utils.html import format_html
from modeltranslation.admin import TranslationAdmin
from django.contrib.admin import AdminSite
from .models import (
    AboutSite,
    MainBackground,
    Quotation,
    About,
    Contact,
    Professions,
    ResumeSection,
    ResumeSectionItem,
    Service,
    ProjectCategory,
    Project,
    ProjectMedia,
    Message,
    AboutImage,
    Interest,
    Skil,
    ServiceFiles,
    MessageSendTelegramUser,
    TelegramBot,
    Page
)

from .forms import CaptchaAdminAuthenticationForm

admin.site.login_form = CaptchaAdminAuthenticationForm

# ==================================================
# ADMIN PANEL SETTINGS
# ==================================================

admin.site.site_header = "Portfolio boshqaruvi"
admin.site.site_title = "Portfolio Admin"
admin.site.index_title = "Sayt kontentini boshqarish"




@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'order']
    list_display_links = ['name']
    list_editable = ['is_active', 'order']
    readonly_fields = ['name', 'url_name', 'name_uz']
    fieldsets = (
            (
                "O'zgartirish mumkin",
                {
                    "fields": (
                        'is_active', 'order'
                    )
                },
            ),
            (
                "O'zgartirish mumkin emas",
                {
                    "fields": (
                        'name', 'url_name', 'name_uz'
                    )
                },
            ),
    )

# ==================================================
# COMMON IMAGE PREVIEW
# ==================================================

class ImagePreviewMixin:
    @admin.display(description="Rasm ko'rinishi")
    def image_preview(self, obj):
        image = getattr(obj, "icon", None)

        if not image:
            image = getattr(obj, "photo", None)

        if not image:
            return "Rasm yuklanmagan"

        try:
            return format_html(
                '<img src="{}" width="110" height="70" '
                'style="object-fit:contain;border-radius:6px;" />',
                image.url,
            )
        except (ValueError, OSError):
            return "Rasmni ko'rsatib bo'lmadi"


# ==================================================
# ABOUT SITE
# ==================================================

@admin.register(AboutSite)
class AboutSiteAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = ("image_preview", "name")
    list_display_links = ("name",)
    search_fields = ("name",)
    ordering = ("name",)
    list_per_page = 20

    fields = ("name", "icon", "image_preview", "is_active")
    readonly_fields = ("image_preview",)

@admin.register(AboutImage)
class AboutImageAdmin(admin.ModelAdmin):
    list_display = ('id', 'about', 'photo_preview', 'main', )
    list_editable = ('main',)
    list_display_links = ('id', 'about')
    search_fields = (
        'about__name',
        'about__surname',
        'about__patronymic',
    )
    list_per_page = 20

    readonly_fields = ('photo_preview',)

    fields = ('about', 'photo', 'photo_preview', 'is_active')

    @admin.display(description='Rasm')
    def photo_preview(self, obj):
        if obj and obj.photo:
            return format_html(
                '<img src="{}" width="100" height="80" '
                'style="object-fit: cover; border-radius: 6px;" />',
                obj.photo.url,
            )
        return 'Rasm yuklanmagan'
# ==================================================
# SITE BACKGROUND
# ==================================================

@admin.register(MainBackground)
class MainBackgroundAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = (
        "image_preview", 'device'
    )

    list_per_page = 20

    fields = (
        "photo", 'device', 'is_active'
    )
    readonly_fields = ("image_preview",)


# ==================================================
# QUOTATION
# ==================================================

@admin.register(Quotation)
class QuotationAdmin(TranslationAdmin):
    list_display = ("author", "short_text", "site_name", "for_all", "is_active")
    list_editable = ("for_all", "site_name")
    list_display_links = ("author",)
    list_filter = ("site_name",)
    search_fields = ("author", "text")
    ordering = ("author",)
    list_per_page = 25

    @admin.display(description="Iqtibos matni")
    def short_text(self, obj):
        return obj.text[:100]


# ==================================================
# ABOUT
# ==================================================

@admin.register(About)
class AboutAdmin(TranslationAdmin):
    list_display = (
        "name",
        "surname",
        "patronymic",
        "birthday",
        "live_city",
        "degree",
    )
    search_fields = (
        "name",
        "surname",
        "patronymic",
        "live_city",
        "degree",
    )
    list_filter = ("degree", "live_city")
    ordering = ("surname", "name")
    list_per_page = 20

    fieldsets = (
        (
            "Shaxsiy ma'lumotlar",
            {
                "fields": (
                    ("name", "surname"),
                    "patronymic",
                    "birthday",
                    "about", 
                    "is_active"
                )
            },
        ),
        (
            "Kasbiy ma'lumotlar",
            {
                "fields": ("degree",'university','university_field')
            },
        ),
        (
            "Manzil",
            {
                "fields": ("live_city", "full_adres")
            },
        ),
    )


# ==================================================
# CONTACT
# ==================================================

@admin.register(Contact)
class ContactAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = (
        "botstrap_icon",
        "name",
        "value",
        "main",
        "order",
    )
    list_display_links = ("name",)
    list_filter = ("main",)
    list_editable = ("main", "order")
    search_fields = ("name", "value")
    ordering = ("order", "name")
    list_per_page = 25

    fields = (
        "name",
        "value",
        "main",
        "order",
        'botstrap_icon',
        "link",
        "is_active",
    )


# ==================================================
# PROFESSIONS
# ==================================================

@admin.register(Professions)
class ProfessionsAdmin(TranslationAdmin):
    list_display = ("name", "for_about", "order","is_active")
    list_display_links = ("name",)
    list_filter = ("for_about",)
    list_editable = ("for_about", "order")
    search_fields = ("name",)
    ordering = ("order", "name")
    list_per_page = 30


# ==================================================
# RESUME SECTION ITEMS INLINE
# ==================================================

class ResumeSectionItemInline(admin.TabularInline):
    model = ResumeSectionItem
    extra = 1
    fields = ("text", "dotted", "order", "file", "file_name")
    ordering = ("order",)
    show_change_link = True


# ==================================================
# RESUME SUBSECTIONS INLINE
# ==================================================

class ResumeSubSectionInline(admin.StackedInline):
    model = ResumeSection
    fk_name = "parent"
    extra = 0
    fields = ("name", "order", )
    ordering = ("order",)
    show_change_link = True


# ==================================================
# RESUME SECTION
# ==================================================

@admin.register(ResumeSection)
class ResumeSectionAdmin(TranslationAdmin):
    list_display = (
        "name",
        "parent",
        "order",
        "items_count",
        "subsections_count",
        "is_active"
    )
    list_display_links = ("name",)
    list_filter = ("parent",)
    list_editable = ("order",)
    search_fields = ("name",)
    ordering = ("order", "name")
    list_per_page = 25

    fieldsets = (
        (
            "Bo'lim ma'lumotlari",
            {
                "fields": ("name", "order", "is_active")
            },
        ),
        (
            "Ota bo'lim",
            {
                "fields": ("parent",)
            },
        ),
    )

    inlines = (
        ResumeSectionItemInline,
        ResumeSubSectionInline,
    )

    @admin.display(description="Elementlar soni")
    def items_count(self, obj):
        return obj.items.count()

    @admin.display(description="Ichki bo'limlar")
    def subsections_count(self, obj):
        return obj.sub_sections.count()


# ==================================================
# RESUME SECTION ITEM
# ==================================================

@admin.register(ResumeSectionItem)
class ResumeSectionItemAdmin(TranslationAdmin):
    list_display = (
        "short_text",
        "section",
        "dotted",
        "order",
        "is_active"
    )
    list_display_links = ("short_text",)
    list_filter = ("dotted", "section")
    list_editable = ("dotted", "order")
    search_fields = ("text", "section__name")
    ordering = ("section", "order")
    list_per_page = 30
    autocomplete_fields = ("section",)

    @admin.display(description="Matn")
    def short_text(self, obj):
        return obj.text[:80]


# ==================================================
# SERVICE
# ==================================================

@admin.register(Service)
class ServiceAdmin(ImagePreviewMixin, TranslationAdmin):
    list_display = ("image_preview", "name", "order", "is_active")
    list_display_links = ("name",)
    search_fields = ("name", "caption")
    list_editable = ("order",)
    ordering = ("order", "name")
    list_per_page = 25
    list_filter = ('is_active',)

    readonly_fields = ("image_preview",)
    fieldsets = (
        (
            "Asosiy",
            {
                "fields": (
                    "name",
                    "caption",
                    "icon",
                    "image_preview",
                    "order",
                    'is_active',
                )
            },
        ),
        (
            "Kontent",
            {
                "fields": (
                    "content",
                )
            },
        ),
        
    )
admin.site.register(ServiceFiles)


# ==================================================
# PROJECT CATEGORY
# ==================================================

@admin.register(ProjectCategory)
class ProjectCategoryAdmin(TranslationAdmin):
    list_display = ("name", "projects_count", "is_active")
    search_fields = ("name",)
    ordering = ("name",)
    list_per_page = 30

    @admin.display(description="Loyihalar soni")
    def projects_count(self, obj):
        return obj.projects.count()


# ==================================================
# PROJECT MEDIA INLINE
# ==================================================

class ProjectMediaInline(admin.TabularInline):
    model = ProjectMedia
    extra = 1
    fields = (
        "file",
        "media_type",
        "main",
        "order",
    )
    ordering = ("order",)
    show_change_link = True


# ==================================================
# PROJECT
# ==================================================

@admin.register(Project)
class ProjectAdmin(TranslationAdmin):
    list_display = (
        "name",
        "category",
        "client",
        "date",
        "media_count",
        "url",
        "is_active",
        "order",
    )
    list_display_links = ("name",)
    list_filter = ("category", "date")
    search_fields = (
        "name",
        "client",
    )
    list_editable = ("category",)
    date_hierarchy = "date"
    ordering = ("-date",)
    list_per_page = 25
    autocomplete_fields = ("category",)

    fieldsets = (
        (
            "Asosiy ma'lumotlar",
            {
                "fields": (
                    "name",
                    "category",
                    "content",
                    "is_active",
                    "order"
                )
            },
        ),
        (
            "Loyiha tafsilotlari",
            {
                "fields": ("client", "date", "url", "domain")
            },
        ),
    )

    inlines = (ProjectMediaInline,)

    @admin.display(description="Media soni")
    def media_count(self, obj):
        return obj.medias.count()


# ==================================================
# PROJECT MEDIA
# ==================================================

@admin.register(ProjectMedia)
class ProjectMediaAdmin(admin.ModelAdmin):
    list_display = (
        "project",
        "media_type",
        "main",
        "order",
    )
    list_display_links = ("project",)
    list_filter = ("media_type", "main", "project")
    list_editable = ("main", "order")
    search_fields = ("project__name",)
    ordering = ("project", "order")
    list_per_page = 30
    autocomplete_fields = ("project",)

    fields = (
        "project",
        "file",
        "media_type",
        "main",
        "order",
    )


# ==================================================
# MESSAGE
# ==================================================

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "email",
        "telegram",
        "subject",
        "short_message",
        "created_at",
    )
    list_display_links = ("name",)
    search_fields = ("name", "email", "telegram", "subject", "msg")
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    list_per_page = 30

    readonly_fields = (
        "name",
        "email",
        "telegram",
        "subject",
        "msg",
        "created_at",
    )

    fields = (
        "name",
        "email",
        "telegram",
        "subject",
        "msg",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    @admin.display(description="Xabar matni")
    def short_message(self, obj):
        return obj.msg[:80]


@admin.register(Interest)
class InterestAdmin(TranslationAdmin):
    list_display = ('name','order')
    list_display_links = ('name',)
    list_editable = ('order',)

@admin.register(Skil)
class SkilAdmin(TranslationAdmin):
    list_display = ('name','persentage','order')
    list_display_links = ('name',)
    list_editable = ('persentage','order',)

@admin.register(MessageSendTelegramUser)
class MessageSendTelegramUserAdmin(admin.ModelAdmin):
    fields = (
        "username", "note", "is_active"
    )
    list_display = (
        "username", "chat_id", "is_active"
    )
    list_editable = ('is_active',)
    list_display_links = ('chat_id','username')

@admin.register(TelegramBot)
class TelegramBotAdmin(admin.ModelAdmin):
    fields = (
        "key", "name", "is_active"
    )
    list_display = (
        "name", "is_active"
    )
    list_editable = ('is_active',)
    list_display_links = ('name',)