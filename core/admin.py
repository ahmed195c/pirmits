from django.contrib.auth.admin import UserAdmin
from .models import Report, Compnay, InspectrReport
from django.contrib import admin
from .models import CustomUser
# Register your models here.

class reportAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'license_number', 'complaint_status', 'created_by', 'assigned_inspector', 'created_at'
    )
    list_filter = ('complaint_status', 'created_by', 'assigned_inspector')
    search_fields = ('license_number', 'place_name', 'area_name', 'complainant_name', 'complainant_phone_number')

admin.site.register(Report, reportAdmin)
admin.site.register(Compnay)
admin.site.register(InspectrReport)



# core/admin.py

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("معلومات إضافية", {"fields": ("full_name", "phone")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("معلومات إضافية", {"fields": ("full_name", "phone")}),
    )
