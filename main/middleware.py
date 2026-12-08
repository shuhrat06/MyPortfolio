from datetime import timedelta
from django.core.cache import cache
from django.http import HttpResponseForbidden, JsonResponse
from django.utils import timezone

from .geo import resolve_request_location
from .models import BlockedIP, Device, DeviceRequest, get_client_ip, parse_basic_client_info


class TrafficGuardMiddleware:
    """
    Eng yuqorida ishlaydi: bloklangan IP/qurilmani darhol rad etadi
    va cache orqali IP / device rate-limit nazoratini bajaradi.
    """

    IGNORED_PREFIXES = ("/static/", "/media/", "/favicon.ico")
    WINDOW_SECONDS = 60
    IP_LIMIT = 120
    DEVICE_LIMIT = 60
    STRIKE_LIMIT_BEFORE_TEMP_BLOCK = 3
    TEMP_BLOCK_MINUTES = 15

    def __init__(self, get_response):
        self.get_response = get_response

    @staticmethod
    def _extract_device_identifier(request, ip_address: str | None) -> str:
        header_device_id = request.headers.get("X-Device-Id", "").strip()
        if header_device_id:
            return header_device_id[:255]
        user_agent = request.headers.get("User-Agent", "")
        return Device.build_fallback_identifier(user_agent, ip_address)

    @staticmethod
    def _is_ip_blocked(ip_address: str) -> bool:
        cache_key = f"blk:ip:{ip_address}"
        cached = cache.get(cache_key)
        if cached is not None:
            return bool(cached)

        blocked_obj = BlockedIP.objects.filter(ip_address=ip_address).first()
        active = bool(blocked_obj and blocked_obj.is_active)
        cache.set(cache_key, 1 if active else 0, timeout=60)
        return active

    @staticmethod
    def _is_device_blocked(device_identifier: str) -> bool:
        cache_key = f"blk:dev:{device_identifier}"
        cached = cache.get(cache_key)
        if cached is not None:
            return bool(cached)

        device = (
            Device.objects.filter(device_identifier=device_identifier)
            .only("is_blocked", "blocked_until")
            .first()
        )
        active = bool(device and device.is_currently_blocked)
        cache.set(cache_key, 1 if active else 0, timeout=30)
        return active

    def _exceeded_limit(self, bucket: str, limit: int) -> bool:
        cache_key = f"rl:{bucket}"
        if cache.add(cache_key, 1, timeout=self.WINDOW_SECONDS):
            return False
        try:
            count = cache.incr(cache_key)
        except ValueError:
            cache.set(cache_key, 1, timeout=self.WINDOW_SECONDS)
            return False
        return count > limit

    def _temp_block_device(self, device_identifier: str, ip_address: str | None) -> None:
        until = timezone.now() + timedelta(minutes=self.TEMP_BLOCK_MINUTES)
        Device.objects.update_or_create(
            device_identifier=device_identifier,
            defaults={
                "blocked_until": until,
                "block_reason": "Rate limit ketma-ket buzildi",
                **({"ip_address": ip_address} if ip_address else {}),
            },
        )
        cache.set(f"blk:dev:{device_identifier}", 1, timeout=self.TEMP_BLOCK_MINUTES * 60)

    @staticmethod
    def _too_many_requests_response(message: str, retry_after: int):
        return JsonResponse(
            {"detail": message},
            status=429,
            headers={"Retry-After": str(retry_after)},
        )

    def __call__(self, request):
        if request.path.startswith(self.IGNORED_PREFIXES):
            return self.get_response(request)

        ip_address = get_client_ip(request)
        device_identifier = self._extract_device_identifier(request, ip_address)
        request.device_identifier = device_identifier

        # 1. IP doimiy/vaqtinchalik bloklanganmi?
        if ip_address and self._is_ip_blocked(ip_address):
            return HttpResponseForbidden("IP manzil bloklangan.")

        # 2. Qurilma bloklanganmi?
        if self._is_device_blocked(device_identifier):
            return HttpResponseForbidden("Qurilma bloklangan.")

        # 3. IP rate limit
        if ip_address and self._exceeded_limit(f"ip:{ip_address}", self.IP_LIMIT):
            return self._too_many_requests_response(
                "IP manzil bo'yicha so'rovlar limiti oshdi.",
                self.WINDOW_SECONDS,
            )

        # 4. Qurilma rate limit + ketma-ket buzishda vaqtinchalik blok
        if self._exceeded_limit(f"dev:{device_identifier}", self.DEVICE_LIMIT):
            strike_key = f"rl:strike:{device_identifier}"
            strikes = cache.get(strike_key, 0) + 1
            cache.set(strike_key, strikes, timeout=3600)

            if strikes >= self.STRIKE_LIMIT_BEFORE_TEMP_BLOCK:
                self._temp_block_device(device_identifier, ip_address)
                cache.delete(strike_key)
                return HttpResponseForbidden(
                    "Juda ko'p urinish sabab qurilma vaqtincha bloklandi. Biroz vaqtdan keyin qayta kiring."
                )

            return self._too_many_requests_response(
                "Qurilma bo'yicha so'rovlar limiti oshdi.",
                self.WINDOW_SECONDS,
            )

        return self.get_response(request)


class DeviceTrackingMiddleware:
    IGNORED_PREFIXES = ("/static/", "/media/", "/favicon.ico")
    SEEN_SYNC_INTERVAL_SECONDS = 60

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith(self.IGNORED_PREFIXES):
            return self.get_response(request)

        user_agent = request.headers.get("User-Agent", "")
        ip_address = get_client_ip(request)
        device_identifier = getattr(request, "device_identifier", None)
        if not device_identifier:
            header_device_id = request.headers.get("X-Device-Id", "").strip()
            device_identifier = (
                header_device_id[:255]
                if header_device_id
                else Device.build_fallback_identifier(user_agent, ip_address)
            )

        platform, browser, os_info = parse_basic_client_info(user_agent)
        location = resolve_request_location(request, ip_address)
        is_auth = bool(getattr(request, "user", None) and request.user.is_authenticated)
        request_user = request.user if is_auth else None

        device, created = Device.objects.get_or_create(
            device_identifier=device_identifier,
            defaults={
                "user_agent": user_agent,
                "ip_address": ip_address,
                "platform": platform,
                "browser": browser,
                "os_info": os_info,
                "country": location["country"],
                "region": location["region"],
                "city": location["city"],
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "location_source": location["location_source"],
            },
        )

        if is_auth and request_user is not None:
            user_cache_key = f"dev:{device.pk}:user:{request_user.pk}"
            if created or not cache.get(user_cache_key):
                device.users.add(request_user)
                cache.set(user_cache_key, 1, timeout=3600)

        now = timezone.now()
        seen_cache_key = f"dev:seen:{device.pk}"
        should_refresh_meta = created or not cache.get(seen_cache_key)

        update_fields = []

        has_fresh_gps = (
            location["location_source"] == "gps"
            and (
                device.latitude != location["latitude"]
                or device.longitude != location["longitude"]
                or device.location_source != "gps"
            )
        )

        if should_refresh_meta or has_fresh_gps:
            device.last_seen = now
            update_fields.append("last_seen")
            cache.set(seen_cache_key, 1, timeout=self.SEEN_SYNC_INTERVAL_SECONDS)

            if user_agent and device.user_agent != user_agent:
                device.user_agent = user_agent
                update_fields.append("user_agent")
            if ip_address and device.ip_address != ip_address:
                device.ip_address = ip_address
                update_fields.append("ip_address")
            if device.platform != platform:
                device.platform = platform
                update_fields.append("platform")
            if device.browser != browser:
                device.browser = browser
                update_fields.append("browser")
            if device.os_info != os_info:
                device.os_info = os_info
                update_fields.append("os_info")

            if location["country"] and device.country != location["country"]:
                device.country = location["country"]
                update_fields.append("country")
            if location["region"] and device.region != location["region"]:
                device.region = location["region"]
                update_fields.append("region")
            if location["city"] and device.city != location["city"]:
                device.city = location["city"]
                update_fields.append("city")
            if location["latitude"] is not None and device.latitude != location["latitude"]:
                device.latitude = location["latitude"]
                update_fields.append("latitude")
            if location["longitude"] is not None and device.longitude != location["longitude"]:
                device.longitude = location["longitude"]
                update_fields.append("longitude")
            if location["location_source"] != "unknown" and device.location_source != location["location_source"]:
                device.location_source = location["location_source"]
                update_fields.append("location_source")

        if update_fields:
            device.save(update_fields=list(dict.fromkeys(update_fields)))

        request.device = device
        request.device_location = location

        response = self.get_response(request)

        # Login jarayonida view ichida login(request, user) chaqirilgan bo'lsa,
        # response qaytganda request.user yangilangan bo'ladi:
        final_is_auth = bool(getattr(request, "user", None) and request.user.is_authenticated)
        final_user = request.user if final_is_auth else None
        if final_is_auth and final_user is not None and final_user != request_user:
            device.users.add(final_user)
            cache.set(f"dev:{device.pk}:user:{final_user.pk}", 1, timeout=3600)

        DeviceRequest.objects.create(
            device=device,
            user=final_user,
            method=request.method,
            path=request.path[:2048],
            query_string=request.META.get("QUERY_STRING", ""),
            status_code=getattr(response, "status_code", None),
            ip_address=ip_address,
            user_agent=user_agent,
            country=location["country"],
            region=location["region"],
            city=location["city"],
            latitude=location["latitude"],
            longitude=location["longitude"],
            location_source=location["location_source"],
            was_authenticated=final_is_auth,
        )

        return response