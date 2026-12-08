from .models import AboutSite, Contact, Quotation, Page


def main_data(request):
    main_contacts = Contact.objects.filter(main=True, is_active=True).order_by('-order')
    site_data = AboutSite.objects.filter(is_active=True).first()
    footer_quotation = Quotation.objects.filter(
        for_all = True, is_active = True
    ).order_by('?').first()
    active_pages = Page.objects.filter(
        is_active = True
    )
    return {
        'main_contacts': main_contacts,
        'site_data': site_data,
        'footer_quotation': footer_quotation,
        'active_pages': active_pages
    }