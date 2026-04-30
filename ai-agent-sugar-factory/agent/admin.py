from django.contrib import admin
from .models import Notice

@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "priority", "sequence", "is_active", "valid_until", "created_at")
    list_filter = ("priority", "is_active")
    search_fields = ("title", "short_text", "description")
    ordering = ("-priority", "sequence")
