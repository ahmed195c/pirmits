# core/services/history_service.py
from django.db import models
from django.contrib.auth.models import User
from django.utils.timezone import localtime
from datetime import datetime, date
from core.models import Report

FIELD_LABELS = {
    'license_number': 'رقم الرخصة',
    'subject_of_complaint': 'موضوع الشكوى',
    'details_of_complaint': 'تفاصيل الشكوى',
    'date_of_complaint': 'تاريخ الشكوى',
    'complainant_name': 'اسم المشتكي',
    'complainant_phone_number': 'هاتف المشتكي',
    'complaint_status': 'حالة الشكوى',
    'notes': 'ملاحظات',
    'place_name': 'اسم المكان',
    'area_name': 'اسم المنطقة',
    'activity_type': 'نوع النشاط',
    'created_by': 'أنشأ بواسطة',
    'assigned_inspector': 'المفتش المستلم',
    'redirect_to': 'المحوّل إليه',
    'inspection_date': 'تاريخ التفتيش',
    'inspection_result': 'نتيجة التفتيش',
    'inspector_notes': 'ملاحظات المفتش',
}

ACTION_MAP = {'+': 'إنشاء', '~': 'تعديل', '-': 'حذف'}

def _fmt_user_fk(value_id):
    if not value_id:
        return "—"
    u = User.objects.filter(pk=value_id).first()
    if not u:
        return f"ID {value_id}"
    full = u.get_full_name()
    return f"{full} (@{u.username})" if full else u.username

FIELD_FORMATTERS = {
    'assigned_inspector': _fmt_user_fk,
    'created_by': _fmt_user_fk,
    'redirect_to': _fmt_user_fk,
}

def get_field_label(field_name: str):
    try:
        return FIELD_LABELS.get(field_name, Report._meta.get_field(field_name).verbose_name)
    except Exception:
        return field_name

def _format_choice(field, value):
    return dict(field.flatchoices).get(value, value)

def _format_fk(field, value_id):
    if not value_id:
        return "—"
    rel_model = field.remote_field.model
    obj = rel_model.objects.filter(pk=value_id).first()
    return str(obj) if obj else f"ID {value_id}"

def _format_datetime(value):
    try:
        return localtime(value).strftime("%Y-%m-%d %H:%M")
    except Exception:
        return value.strftime("%Y-%m-%d %H:%M")

def _format_date(value):
    return value.strftime("%Y-%m-%d")

def render_value(field_name, raw_value):
    if field_name in FIELD_FORMATTERS:
        try:
            return FIELD_FORMATTERS[field_name](raw_value)
        except Exception:
            return raw_value or "—"

    if raw_value in (None, "", [], {}):
        return "—"

    try:
        field = Report._meta.get_field(field_name)
    except Exception:
        return raw_value

    if getattr(field, "choices", None):
        return _format_choice(field, raw_value)

    if isinstance(field, models.ForeignKey):
        return _format_fk(field, raw_value)

    if isinstance(raw_value, datetime):
        return _format_datetime(raw_value)
    if isinstance(raw_value, date):
        return _format_date(raw_value)

    if isinstance(raw_value, bool):
        return "نعم" if raw_value else "لا"

    return raw_value

def build_history_rows(report: Report):
    history = list(report.history.select_related('history_user').order_by('-history_date'))
    rows = []
    for i, current in enumerate(history):
        changes = []
        if i + 1 < len(history):
            previous = history[i + 1]
            diff = current.diff_against(previous)
            for c in diff.changes:
                field_name = c.field
                changes.append({
                    'field': get_field_label(field_name),
                    'old': render_value(field_name, c.old),
                    'new': render_value(field_name, c.new),
                })
        rows.append({
            'date': current.history_date,
            'user': current.history_user,
            'action': ACTION_MAP.get(current.history_type, 'غير معروف'),
            'changes': changes,
        })
    return rows
