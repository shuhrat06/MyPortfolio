from captcha.fields import CaptchaField
from django.contrib.admin.forms import AdminAuthenticationForm


class CaptchaAdminAuthenticationForm(AdminAuthenticationForm):
    captcha = CaptchaField()