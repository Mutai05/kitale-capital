from django.contrib import admin

from .models import ComplaintEscalation, FormalComplaint, SupportSLA, SupportMessage, SupportTicket


@admin.register(SupportSLA)
class SupportSLAAdmin(admin.ModelAdmin):
    list_display = ("category", "priority", "first_response_minutes", "resolution_hours", "escalation_hours", "is_active")
    list_filter = ("category", "priority", "is_active")


@admin.register(FormalComplaint)
class FormalComplaintAdmin(admin.ModelAdmin):
    list_display = ("ticket", "category", "status", "investigating_officer", "received_at")
    list_filter = ("category", "status", "received_at")
    search_fields = ("ticket__reference", "ticket__name", "ticket__subject")


admin.site.register(SupportTicket)
admin.site.register(SupportMessage)
