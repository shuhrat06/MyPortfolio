from modeltranslation.translator import register, TranslationOptions
from .models import (
    Quotation,
    About,
    Professions,
    ResumeSection,
    ResumeSectionItem,
    Service,
    ProjectCategory,
    Project,
    Interest,
    Skil
)

@register(Quotation)
class QuotationTranslate(TranslationOptions):
    fields = ('text','author')

@register(About)
class AboutTranslate(TranslationOptions):
    fields = ('name','surname','patronymic','about','live_city','full_adres','degree','university','university_field')

@register(Professions)
class ProfessionsTranslate(TranslationOptions):
    fields = ('name',)

@register(ResumeSection)
class ResumeSectionTranslate(TranslationOptions):
    fields = ('name',)

@register(ResumeSectionItem)
class ResumeSectionItemTranslate(TranslationOptions):
    fields = ('text','file_name')

@register(Service)
class ServiceTranslate(TranslationOptions):
    fields = ('name','caption','content')

@register(ProjectCategory)
class ProjectCategoryTranslate(TranslationOptions):
    fields = ('name',)

@register(Project)
class ProjectTranslate(TranslationOptions):
    fields = ('name','content',)

@register(Interest)
class InterestTranslate(TranslationOptions):
    fields = ('name',)

@register(Skil)
class SkilTranslate(TranslationOptions):
    fields = ('name',)