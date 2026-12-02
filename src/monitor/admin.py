from django.contrib import admin
from .models import Website, CheckResult


@admin.register(Website)
class WebsiteAdmin(admin.ModelAdmin):
    list_display = ('name', 'url', 'is_active', 'current_status', 'uptime_percentage', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'url')


@admin.register(CheckResult)
class CheckResultAdmin(admin.ModelAdmin):
    list_display = ('website', 'status', 'response_time_ms', 'status_code', 'checked_at')
    list_filter = ('status', 'website')
    readonly_fields = ('website', 'status', 'response_time_ms', 'status_code', 'error_message', 'ai_explanation', 'checked_at')
