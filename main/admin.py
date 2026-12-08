from django.contrib import admin
from django.core.cache import cache
from .models import BlockedIP, Device, DeviceRequest


@admin.register(BlockedIP)
class BlockedIPAdmin(admin.ModelAdmin):
    list_display = (
        "ip_address",
        "is_permanent",
        "blocked_until",
        "active_status",
        "reason",
        "updated_at",
    )
    list_filter = (
        "is_permanent",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "ip_address",
        "reason",
    )
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "updated_at"

    fieldsets = (
        (
            "IP va bloklash sozlamalari",
            {
                "fields": (
                    "ip_address",
                    "is_permanent",
                    "blocked_until",
                    "reason",
                )
            },
        ),
        (
            "Sanalar",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    @admin.display(boolean=True, description="Faol blok")
    def active_status(self, obj):
        return obj.is_active

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        cache.delete(f"blk:ip:{obj.ip_address}")

    def delete_model(self, request, obj):
        ip = obj.ip_address
        super().delete_model(request, obj)
        cache.delete(f"blk:ip:{ip}")

    def delete_queryset(self, request, queryset):
        ips = list(queryset.values_list("ip_address", flat=True))
        super().delete_queryset(request, queryset)
        for ip in ips:
            cache.delete(f"blk:ip:{ip}")


class DeviceRequestInline(admin.TabularInline):
    model = DeviceRequest
    extra = 0
    can_delete = False
    fields = (
        "user",
        "method",
        "path",
        "status_code",
        "was_authenticated",
        "ip_address",
        "city",
        "country",
        "location_source",
        "created_at",
    )
    readonly_fields = (
        "user",
        "method",
        "path",
        "status_code",
        "was_authenticated",
        "ip_address",
        "city",
        "country",
        "location_source",
        "created_at",
    )
    ordering = ("-created_at",)
    show_change_link = True

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = (
        "short_identifier",
        "platform",
        "os_info",
        "browser",
        "ip_address",
        "city",
        "country",
        "location_source",
        "is_blocked",
        "blocked_until",
        "requests_count",
        "last_seen",
    )
    list_filter = (
        "is_blocked",
        "country",
        "region",
        "city",
        "location_source",
        "platform",
        "os_info",
        "browser",
        "last_seen",
        "created_at",
    )
    search_fields = (
        "device_identifier",
        "ip_address",
        "user_agent",
        "country",
        "region",
        "city",
        "block_reason",
    )
    readonly_fields = ("created_at", "last_seen")
    list_editable = (
        'is_blocked',
    )
    inlines = [DeviceRequestInline]
    date_hierarchy = "last_seen"
    actions = ["block_devices_permanently", "unblock_devices"]

    fieldsets = (
        (
            "Foydalanuvchi va holat",
            {
                "fields": (
                    "users",
                    "device_identifier",
                )
            },
        ),
        (
            "Bloklash sozlamalari",
            {
                "fields": (
                    "is_blocked",
                    "blocked_until",
                    "block_reason",
                )
            },
        ),
        (
            "Qurilma va tarmoq ma'lumotlari",
            {
                "fields": (
                    "platform",
                    "os_info",
                    "browser",
                    "ip_address",
                    "user_agent",
                )
            },
        ),
        (
            "Joylashuv (Location)",
            {
                "fields": (
                    "location_source",
                    "country",
                    "region",
                    "city",
                    "latitude",
                    "longitude",
                )
            },
        ),
        (
            "Sanalar",
            {
                "fields": (
                    "created_at",
                    "last_seen",
                )
            },
        ),
    )

    @admin.display(description="Qurilma ID")
    def short_identifier(self, obj):
        return f"{obj.device_identifier[:16]}..."

    @admin.display(description="So'rovlar soni")
    def requests_count(self, obj):
        return obj.requests.count()

    @admin.action(description="Tanlangan qurilmalarni doimiy bloklash")
    def block_devices_permanently(self, request, queryset):
        identifiers = list(queryset.values_list("device_identifier", flat=True))
        queryset.update(is_blocked=True)
        for ident in identifiers:
            cache.delete(f"blk:dev:{ident}")

    @admin.action(description="Tanlangan qurilmalarni blokdan chiqarish")
    def unblock_devices(self, request, queryset):
        identifiers = list(queryset.values_list("device_identifier", flat=True))
        queryset.update(is_blocked=False, blocked_until=None, block_reason="")
        for ident in identifiers:
            cache.delete(f"blk:dev:{ident}")

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        cache.delete(f"blk:dev:{obj.device_identifier}")

    def delete_model(self, request, obj):
        ident = obj.device_identifier
        super().delete_model(request, obj)
        cache.delete(f"blk:dev:{ident}")

    def delete_queryset(self, request, queryset):
        identifiers = list(queryset.values_list("device_identifier", flat=True))
        super().delete_queryset(request, queryset)
        for ident in identifiers:
            cache.delete(f"blk:dev:{ident}")


@admin.register(DeviceRequest)
class DeviceRequestAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "device",
        "method",
        "short_path",
        "status_code",
        "was_authenticated",
        "ip_address",
        "city",
        "country",
        "location_source",
        "created_at",
    )
    list_filter = (
        "user",
        "device",
        "method",
        "status_code",
        "was_authenticated",
        "country",
        "city",
        "location_source",
        "created_at",
    )
    search_fields = (
        "user",
        "path",
        "query_string",
        "ip_address",
        "user_agent",
        "country",
        "region",
        "city",
        "device__device_identifier",
    )
    readonly_fields = (
        "device",
        "user",
        "method",
        "path",
        "query_string",
        "status_code",
        "ip_address",
        "user_agent",
        "country",
        "region",
        "city",
        "latitude",
        "longitude",
        "location_source",
        "was_authenticated",
        "created_at",
    )
    list_select_related = ("device", "user")
    autocomplete_fields = ("device",)
    date_hierarchy = "created_at"

    @admin.display(description="Biriktirilgan user")
    def device_user(self, obj):
        return obj.device.user

    @admin.display(description="Yo'l (path)")
    def short_path(self, obj):
        if len(obj.path) > 60:
            return f"{obj.path[:57]}..."
        return obj.path

    def has_add_permission(self, request):
        return False