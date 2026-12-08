from django.db import models


class Page(models.Model):
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    order = models.SmallIntegerField(default=1)
    url_name = models.CharField(max_length=100, null=True, blank=True)
    name_uz = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return f"{self.name} | is_active: {self.is_active} | order: {self.order}"

    class Meta:
        ordering = ['-order', 'id']
    

class AboutSite(models.Model):
    name = models.CharField(max_length=100)
    icon = models.ImageField(upload_to='site_icon')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class MainBackground(models.Model):
    photo = models.ImageField(upload_to='site_backgrounds')
    device = models.CharField(
        max_length=50,
        choices=[
            ('mobile', 'mobile'),
            ('desktop', 'desktop'),
            ('unknown', 'unknown'),
            ('all', 'all')
        ],
        default='desktop'
    )
    is_active = models.BooleanField(default=True)


class Quotation(models.Model):
    class SiteName(models.TextChoices):
        HOME = 'home', 'home'
        ABOUT = 'about', 'about'
        RESUME = 'resume', 'resume'
        SERVICES = 'services', 'services'
        PROJECTS = 'projects', 'projects'
    author = models.CharField(max_length=100)
    text = models.TextField()
    site_name = models.CharField(
        max_length=50,
        choices=SiteName.choices,
        null=True, blank=True
    )
    for_all = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.author} | {self.text[:30]}"



class About(models.Model):
    name = models.CharField(max_length=50)
    surname = models.CharField(max_length=50)
    patronymic = models.CharField(max_length=50)
    about = models.TextField(null=True, blank=True)
    birthday = models.DateField()
    live_city = models.CharField(max_length=250)
    full_adres = models.TextField(null=True, blank=True)
    degree = models.CharField(max_length=50)
    university = models.CharField(max_length=200, null=True, blank=True)
    university_field = models.CharField(max_length=200, null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.get_full_name()

    def get_full_name(self):
        return f"{self.name} {self.surname}"
    
    def get_full_name1(self):
        return f"{self.name} {self.surname} {self.patronymic}"

class AboutImage(models.Model):
    about = models.ForeignKey(
        About,
        on_delete=models.CASCADE,
        related_name='images'
    )
    photo = models.ImageField(upload_to='about_images/')
    main = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"main: {self.main}"




class Contact(models.Model):
    name = models.CharField(max_length=50)
    botstrap_icon = models.CharField(max_length=300, null=True, blank=True)
    value = models.TextField()
    main = models.BooleanField(default=False)
    order = models.SmallIntegerField(default=1)
    link = models.CharField(max_length=300, null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Professions(models.Model):
    name = models.CharField(max_length=50)
    for_about = models.BooleanField(default=False)
    main = models.BooleanField(default=False)
    order = models.SmallIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} | for_about:{self.for_about}"

class Interest(models.Model):
    name = models.CharField(max_length=250)
    botstrap_icon = models.CharField(max_length=100)
    link = models.URLField(max_length=500, null=True, blank=True)
    order = models.SmallIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Skil(models.Model):
    name = models.CharField(max_length=250)
    persentage = models.SmallIntegerField(default=100)
    order = models.SmallIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} | {self.persentage}%"


class ResumeSection(models.Model):
    name = models.CharField(max_length=300)
    order = models.SmallIntegerField(default=1)

    parent = models.ForeignKey(
        'self', 
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sub_sections'
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-order']

    def __str__(self):
        return self.name

class ResumeSectionItem(models.Model):
    text = models.TextField()
    dotted = models.BooleanField(default=False)
    order = models.SmallIntegerField(default=1)
    file = models.FileField(upload_to="resume/", null=True, blank=True)
    file_name = models.CharField(max_length=300, null=True, blank=True)
    is_active = models.BooleanField(default=True)

    section = models.ForeignKey(
        ResumeSection,
        on_delete=models.CASCADE,
        related_name="items"
    )

    class Meta:
        ordering = ['-order']

    def __str__(self):
        return f"{self.text[:30]} | dotted: {self.dotted}"

class Service(models.Model):
    name = models.CharField(max_length=250)
    caption = models.TextField()
    order = models.SmallIntegerField(default=1)
    icon = models.ImageField(upload_to='services', null=True, blank=True)
    botstrap_icon = models.CharField(max_length=300)
    content = models.TextField(null=True, blank=True)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class ServiceFiles(models.Model):
    file = models.FileField(upload_to="services/", null=True, blank=True)
    is_active = models.BooleanField(default=True)


class ProjectCategory(models.Model):
    name = models.CharField(max_length=50)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name

class Project(models.Model):
    category = models.ForeignKey(
        ProjectCategory,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='projects'
    )
    name = models.CharField(max_length=250)
    content = models.TextField(null=True, blank=True)
    client = models.CharField(max_length=250)
    date = models.DateField()
    url = models.URLField(max_length=500, blank=True, null=True)
    domain = models.CharField(max_length=150, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=1)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['-order']

class ProjectMedia(models.Model):
    class MediaType(models.TextChoices):
        PHOTO = 'photo', 'photo'
        VIDEO = 'video', 'video'

    file = models.FileField(upload_to='projects')
    media_type = models.CharField(
        max_length=20,
        choices=MediaType.choices,
        default=MediaType.PHOTO
    )
    main = models.BooleanField(default=False)
    order = models.SmallIntegerField(default=1)
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='medias'
    )
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.project.name} — {self.media_type}"

    class Meta:
        ordering = ['-main','-order']

class Message(models.Model):
    name = models.CharField(max_length=250)    
    email = models.EmailField()
    telegram = models.TextField(null=True, blank=True)
    subject = models.CharField(max_length=250, null=True, blank=True)
    msg = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} | {self.msg[:30]}"

class MessageSendTelegramUser(models.Model):
    username = models.CharField(max_length=150, null=True, blank=True)
    chat_id = models.BigIntegerField(null=True, blank=True, editable=False)
    note = models.TextField(null=True, blank=True)
    is_active = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.username} | {self.is_active}"

class TelegramBot(models.Model):
    key = models.TextField()
    name = models.TextField()
    is_active = models.BooleanField(default=False)

    def __str__(self):
        return self.name

