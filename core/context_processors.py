# accounts/context_processors.py
from django.conf import settings

def user_role_flags(request):
    

    user = getattr(request, 'user', None)
    flags = {
        'is_inspector': False,
        'is_admin_role': False,
        'is_data_entry': False,
        'user_role': '',
        'can_reciver_complain':False,
        'is_super': False
    }

    if user and user.is_authenticated:
        # إذا سوبر يوزر - عطِه كل الصلاحيات للعرض
        if user.is_superuser:
            flags['is_inspector'] = True
            flags['is_admin_role'] = True
            flags['is_data_entry'] = True
            flags['can_reciver_complain'] = True
            flags['user_role'] = 'Superuser'
            flags['is_super'] = True
            return flags

    if user and user.is_authenticated:
        # تعديل أسماء الجروبات هنا حسب اللي عندك بالـ DB
        if user.groups.filter(name='inspector').exists():
            flags['is_inspector'] = True
            flags['can_reciver_complain']= True
            flags['user_role'] = 'Inspector'
        elif user.groups.filter(name='Admins').exists():
            flags['is_admin_role'] = True
            flags['user_role'] = 'Admin'
        elif user.groups.filter(name='data_entry').exists():
            flags['is_data_entry'] = True
            flags['user_role'] = 'DataEntry'
        # لو ممكن يكون العضو بأكثر من جروب وتريد إعطاء أولوية،
        # غيّر elif إلى if حسب منطقك.
    return flags
