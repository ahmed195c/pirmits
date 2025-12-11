from django.db import models

from simple_history.models import HistoricalRecords
from django.conf import settings

# core/models.py
# core/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    full_name = models.CharField("الاسم الكامل", max_length=150, blank=True)
    phone = models.CharField("الهاتف", max_length=20, blank=True)

    def __str__(self):
        return self.full_name or self.get_full_name() or self.username


class Compnay(models.Model):
    company_name = models.TextField(default='none')
    compnay_number = models.IntegerField()

# Create your models here.
class Report(models.Model):
    license_number = models.IntegerField(default=0, verbose_name="رقم الرخصة")
    place_name = models.CharField(max_length=200, default='', verbose_name="اسم المكان")
    area_name = models.CharField(max_length=200, default='', verbose_name="اسم المنطقة")
    activity_type = models.CharField(max_length=200, default='', verbose_name="نوع النشاط")
    subject_of_complaint = models.CharField(default='', max_length=200, verbose_name="موضوع الشكوى")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإنشاء")
    details_of_complaint = models.TextField(default='', verbose_name="تفاصيل الشكوى")
    date_of_complaint = models.DateField(null=True, blank=True, verbose_name="تاريخ الشكوى")
    complainant_name = models.CharField(max_length=100, default='', verbose_name="اسم المشتكي")
    complainant_phone_number = models.CharField(max_length=15, default='', verbose_name="هاتف المشتكي")

    STATUS_CHOICES = [
        ('Open', 'مفتوحة'),
        ('In Progress', 'قيد المعالجة'),
        ('Closed', 'مغلقة'),
    ]
    complaint_status = models.CharField(
        max_length=50, choices=STATUS_CHOICES, default='Open', verbose_name="حالة الشكوى"
    )
    notes = models.TextField(default='', blank=True, verbose_name="ملاحظات")

    inspection_date = models.DateField(null=True, blank=True, verbose_name="تاريخ التفتيش")
    inspection_result = models.TextField(default='', blank=True, verbose_name="نتيجة التفتيش")
    inspector_notes = models.TextField(default='', blank=True, verbose_name="ملاحظات المفتش")

    history = HistoricalRecords(user_model=settings.AUTH_USER_MODEL)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='created_reports', verbose_name="منشئ البلاغ"
    )
    assigned_inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='assigned_reports', verbose_name="بيانات الشخص المختص"
    )
    redirect_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='redirected_reports', verbose_name="تحويل إلى"
    )

        
    class Meta:
        permissions = [
        #هنا ممكن تضيف صلاحيات والصلاحيه الي تنضاف ماتتعدل ولا تنحذف 
        ]
        verbose_name_plural = "البلاغات"
        ordering = ['-id']

    def __str__(self):
        return f"report #{self.id} - {self.subject_of_complaint[:30]}"

    @property
    def is_claimed(self):
        return self.assigned_inspector is not None

    def claim(self, user: settings.AUTH_USER_MODEL):
        if self.assigned_inspector is not None:
            raise ValueError('Report already claimed')
        self.assigned_inspector = user
        self.complaint_status = 'In Progress'
        self.save()

class InspectrReport(models.Model):
    note1 = models.CharField(max_length=200)
    inspector = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL, null=True, blank=True,related_name="inspector_reports")
    report = models.ForeignKey(Report, on_delete=models.SET_NULL, null=True, blank=True, related_name="inspector_reports")

class Company(models.Model):
    company_name = models.CharField(max_length=200)
    address = models.CharField(max_length=300)
    license_number = models.IntegerField()
    license_expiry_date = models.DateField()
    activity_name = models.CharField(max_length=200)

    def __str__(self):
        return self.company_name