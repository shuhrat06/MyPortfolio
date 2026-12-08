from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.db.models import Q
from .models import (
    MainBackground,
    Professions,
    About,
    Quotation,
    Skil,
    Interest,
    Contact,
    AboutImage,
    ResumeSection,
    ResumeSectionItem,
    Service,
    Message,
    TelegramBot,
    Project,
    ProjectCategory,
    ProjectMedia
)
from t_bot.bot import send_message_async
import datetime
import random

bright_colors = [
    "red",
    "lime",
    "yellow",
    "cyan",
    "aqua",
    "magenta",
    "fuchsia",
    "orange",
    "gold",
    "hotpink",
    "deeppink",
    "coral",
    "tomato",
    "orangered",
    "chartreuse",
    "springgreen",
    "greenyellow",
    "lawngreen",
    "dodgerblue",
    "deepskyblue",
    "lightskyblue",
    "turquoise",
    "aquamarine",
    "violet",
    "orchid",
    "plum",
    "crimson",
    "salmon",
    "khaki",
    "goldenrod",
    "mediumspringgreen",
    "mediumvioletred",
    "royalblue",
    "blueviolet",
    "indigo",
]


def get_device_type(request) -> str:
    """
    Request asosida qurilma turini qaytaradi:
    'mobile', 'desktop' yoki 'unknown'.
    """
    user_agent = (request.headers.get("User-Agent") or "").strip().lower()
    if not user_agent:
        return "unknown"

    mobile_tokens = (
        "android",
        "iphone",
        "ipod",
        "windows phone",
        "blackberry",
        "bb10",
        "opera mini",
        "opera mobi",
        "mobile",
        "fennec",
        "iemobile",
        "webos",
    )
    if any(token in user_agent for token in mobile_tokens):
        return "mobile"

    desktop_tokens = (
        "windows nt",
        "macintosh",
        "mac os x",
        "x11",
        "cros",      # ChromeOS
        "linux",
    )
    if any(token in user_agent for token in desktop_tokens):
        return "desktop"

    return "unknown"


class HomePage(View):
    def get(self, request):
        device_type = get_device_type(request)
        site_background = MainBackground.objects.filter(
            device = device_type, is_active = True
        ).order_by('?').first()
        if not site_background:
            site_background = MainBackground.objects.filter(
                device = 'all', is_active=True
            ).order_by('?').first()
        professions = Professions.objects.filter(main=True, is_active=True).order_by('-order')
        full_name = About.objects.filter(is_active=True).first().get_full_name()

        context = {
            'site_background': site_background,
            'professions': professions,
            'full_name': full_name
        }

        return render(request, 'index.html', context)


def get_quotation():
    quotation = Quotation.objects.filter(
        site_name='about', is_active=True
    ).order_by('?').first()
    if not quotation:
        quotation = Quotation.objects.filter(
            for_all=True, is_active=True
        ).order_by('?').first()
    return quotation


class AboutPage(View):
    def get(self, request):
        quotation = get_quotation()
        about = About.objects.filter(is_active=True).first()
        about.email = Contact.objects.filter(
            name = "Email"
        ).first().value
        about.age = datetime.date.today().year - about.birthday.year
        professions_for_about = Professions.objects.filter(
            for_about=True, is_active=True
        ).order_by('?')
        skills = Skil.objects.filter(is_active=True).order_by('-order')
        interests = Interest.objects.filter(is_active=True).order_by('-order')
        for i in interests:
            i.icon_color = random.choice(bright_colors)
        about_image = AboutImage.objects.filter(is_active=True).order_by('-main','?').first()

        context = {
            'quotation': quotation,
            'about': about,
            'about_image': about_image,
            'professions_for_about': professions_for_about,
            'skills': skills,
            'interests': interests,
        }

        return render(request, 'about.html',context)


class ResumePage(View):
    def get(self, request):
        quotation = get_quotation()
        resume_sections = ResumeSection.objects.filter(parent = None, is_active=True)

        context = {
            'quotation': quotation,
            'resume_sections': resume_sections,
        }

        return render(request, 'resume.html', context)


class ServicesPage(View):
    def get(self, request):
        quotation = get_quotation()
        services = Service.objects.filter(
            is_active = True
        )

        context = {
            'quotation': quotation,
            'services': services,
        }

        return render(request, 'services.html', context)


class ServiceDetailPage(View):
    def get(self, request, pk):
        service = get_object_or_404(Service, id=pk, is_active=True)
        quotation = get_quotation()
        context = {
            'quotation': quotation,
            'service': service,
        }

        return render(request, 'service-details.html', context)


class ContactPage(View):
    def get(self, request):
        quotation = get_quotation()

        contacts = Contact.objects.filter(is_active=True).order_by(
            '-main','-order'
        )
        
        context = {
            'quotation': quotation,
            'contacts': contacts
        }

        return render(request, 'contact.html', context)

    def post(self, request):
        name = request.POST.get("name")
        email = request.POST.get("email")
        telegram = request.POST.get("telegram")
        subject = request.POST.get("subject")
        msg = request.POST.get("message")

        if not (name and email and msg):
            return self.get(request)

        message = Message.objects.create(
            name=name, 
            email=email, 
            telegram=telegram,
            subject=subject, 
            msg=msg)

        if TelegramBot.objects.filter(is_active=True).exists():
            send_message_async(message)

        return self.get(request)


class ProjectsPage(View):
    def get(self, request):
        quotation = get_quotation()
        categories = ProjectCategory.objects.filter(is_active=True)
        choosed_category = request.GET.get('category')
        projects = Project.objects.filter(
            is_active = True
        ).order_by('-order')
        if choosed_category and choosed_category != "all":
            projects = projects.filter(
                category__name=choosed_category
            )
        
        context = {
            'quotation': quotation,
            'choosed_category': choosed_category,
            'categories': categories,
            'projects': projects
        }

        return render(request, "projects.html", context)


class ProjectDetailPage(View):
    def get(self, request, pk):
        quotation = get_quotation()

        project = get_object_or_404(Project, id=pk, is_active=True)
        
        context = {
            'quotation': quotation,
            'project': project
        }

        return render(request, "project-details.html", context)
