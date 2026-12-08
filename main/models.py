import hashlib
from django.conf import settings
from django.db import models
from django.utils import timezone


def get_client_ip(request) -> str | None:
    forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def parse_basic_client_info(user_agent: str) -> tuple[str, str, str]:
    ua_lower = user_agent.lower()

    if "android" in ua_lower:
        os_info, platform = "Android", "Mobile"
    elif "iphone" in ua_lower or "ipad" in ua_lower or "ios" in ua_lower:
        os_info, platform = "iOS", "Mobile"
    elif "windows" in ua_lower:
        os_info, platform = "Windows", "Desktop"
    elif "mac os" in ua_lower or "macintosh" in ua_lower:
        os_info, platform = "macOS", "Desktop"
    elif "linux" in ua_lower:
        os_info, platform = "Linux", "Desktop"
    else:
        os_info, platform = "Unknown", "Unknown"

    if "edg/" in ua_lower:
        browser = "Edge"
    elif "opr/" in ua_lower or "opera" in ua_lower:
        browser = "Opera"
    elif "chrome/" in ua_lower or "crios" in ua_lower:
        browser = "Chrome"
    elif "firefox/" in ua_lower or "fxios" in ua_lower:
        browser = "Firefox"
    elif "safari/" in ua_lower:
        browser = "Safari"
    else:
        browser = "Other"

    return platform, browser, os_info


class BlockedIP(models.Model):
    ip_address = models.GenericIPAddressField(unique=True, db_index=True, verbose_name="IP manzil")
    is_permanent = models.BooleanField(default=True, db_index=True, verbose_name="Doimiy blok")
    blocked_until = models.DateTimeField(
        null=True, blank=True, db_index=True, verbose_name="Vaqtinchalik blok tugash vaqti"
    )
    reason = models.CharField(max_length=255, blank=True, default="", verbose_name="Sabab")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan vaqt")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Yangilangan vaqt")

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        mode = "PERMANENT" if self.is_permanent else f"UNTIL {self.blocked_until}"
        return f"{self.ip_address} ({mode})"

    @property
    def is_active(self) -> bool:
        if self.is_permanent:
            return True
        if self.blocked_until and self.blocked_until > timezone.now():
            return True
        return False


class Device(models.Model):
    class LocationSource(models.TextChoices):
        UNKNOWN = "unknown", "Noma'lum"
        GEOIP = "geoip", "IP (GeoIP)"
        GPS = "gps", "GPS / Frontend"

    users = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="devices",
        verbose_name="Foydalanuvchilar",
    )
    device_identifier = models.CharField(
        max_length=255,
        unique=True,
        db_index=True,
        verbose_name="Qurilma identifikatori",
    )

    is_blocked = models.BooleanField(default=False, db_index=True, verbose_name="Doimiy bloklanganmi")
    blocked_until = models.DateTimeField(
        null=True, blank=True, db_index=True, verbose_name="Vaqtinchalik blok tugash vaqti"
    )
    block_reason = models.CharField(max_length=255, blank=True, default="", verbose_name="Bloklash sababi")

    user_agent = models.TextField(blank=True, default="", verbose_name="User-Agent")
    ip_address = models.GenericIPAddressField(null=True, blank=True, db_index=True, verbose_name="IP manzil")
    platform = models.CharField(max_length=100, blank=True, default="", verbose_name="Platforma")
    browser = models.CharField(max_length=100, blank=True, default="", verbose_name="Brauzer")
    os_info = models.CharField(max_length=100, blank=True, default="", verbose_name="Operatsion tizim")

    # Oxirgi aniqlangan joylashuv ma'lumotlari
    country = models.CharField(max_length=100, blank=True, default="", db_index=True, verbose_name="Mamlakat")
    region = models.CharField(max_length=100, blank=True, default="", verbose_name="Viloyat / Mintaqa")
    city = models.CharField(max_length=100, blank=True, default="", db_index=True, verbose_name="Shahar")
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="Kenglik (Latitude)"
    )
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="Uzunlik (Longitude)"
    )
    location_source = models.CharField(
        max_length=20,
        choices=LocationSource.choices,
        default=LocationSource.UNKNOWN,
        verbose_name="Joylashuv manbasi",
    )

    last_seen = models.DateTimeField(auto_now=True, db_index=True, verbose_name="Oxirgi faollik")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan vaqt")

    class Meta:
        ordering = ["-last_seen"]

    def __str__(self):
        usernames = list(self.users.values_list("username", flat=True)[:2])
        if usernames:
            extra = "+" if self.users.count() > 2 else ""
            user_label = ", ".join(usernames) + extra
        else:
            user_label = "Anonymous"
        loc = f"{self.city}, {self.country}".strip(", ")
        return f"{self.device_identifier[:16]} ({user_label}) - {loc or 'No loc'}"

    @property
    def is_currently_blocked(self) -> bool:
        if self.is_blocked:
            return True
        if self.blocked_until and self.blocked_until > timezone.now():
            return True
        return False

    @staticmethod
    def build_fallback_identifier(user_agent: str, ip_address: str | None) -> str:
        raw = f"{user_agent}|{ip_address or ''}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


class DeviceRequest(models.Model):
    device = models.ForeignKey(
        Device,
        on_delete=models.CASCADE,
        related_name="requests",
        verbose_name="Qurilma",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="device_requests",
        verbose_name="Foydalanuvchi",
    )
    method = models.CharField(max_length=10, verbose_name="HTTP metod")
    path = models.CharField(max_length=2048, verbose_name="So'rov yo'li")
    query_string = models.TextField(blank=True, default="", verbose_name="Query string")
    status_code = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name="Status kodi")
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name="IP manzil")
    user_agent = models.TextField(blank=True, default="", verbose_name="User-Agent")

    # So'rov paytidagi joylashuv
    country = models.CharField(max_length=100, blank=True, default="", verbose_name="Mamlakat")
    region = models.CharField(max_length=100, blank=True, default="", verbose_name="Viloyat / Mintaqa")
    city = models.CharField(max_length=100, blank=True, default="", verbose_name="Shahar")
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="Kenglik (Latitude)"
    )
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="Uzunlik (Longitude)"
    )
    location_source = models.CharField(
        max_length=20,
        choices=Device.LocationSource.choices,
        default=Device.LocationSource.UNKNOWN,
        verbose_name="Joylashuv manbasi",
    )

    was_authenticated = models.BooleanField(
        default=False,
        db_index=True,
        verbose_name="So'rov paytida autentifikatsiya qilinganmi",
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="Vaqt")

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["device", "-created_at"]),
            models.Index(fields=["user", "-created_at"]),
        ]

    def __str__(self):
        user_part = self.user.get_username() if self.user else "Anonymous"
        return f"[{self.method}] {self.path} - {user_part} ({self.status_code})"


