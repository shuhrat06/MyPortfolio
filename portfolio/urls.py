from django.urls import path, include
from .views import (
    HomePage,
    AboutPage,
    ResumePage,
    ServicesPage,
    ServiceDetailPage,
    ContactPage,
    ProjectsPage,
    ProjectDetailPage
)

urlpatterns = [
    path('', HomePage.as_view(), name='p-home'),
    path('about/', AboutPage.as_view(), name='p-about'),
    path('resume/', ResumePage.as_view(), name='p-resume'),
    path('services/', ServicesPage.as_view(), name='p-services'),
    path('services/<int:pk>/', ServiceDetailPage.as_view(), name='p-service-detail'),
    path('contact/', ContactPage.as_view(), name='p-contact'),
    path('projects/', ProjectsPage.as_view(), name='p-projects'),
    path('projects/<int:pk>/', ProjectDetailPage.as_view(), name='p-project-detail'),
]