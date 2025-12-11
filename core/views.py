from django.shortcuts import render, redirect,  get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.views import LoginView
from django.contrib.auth import logout,login
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.db.models import Case, When, Value, IntegerField
from .forms import ReportForm , SignUpForm, CustomLoginForm,InspectorReportForm

from .models import Report ,CustomUser, InspectrReport
from .services.history_service import build_history_rows
from django.conf import settings
from django.http import HttpResponseForbidden
from functools import wraps

def group_required(group_name):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if request.user.is_authenticated and request.user.groups.filter(name=group_name).exists():
                return view_func(request, *args, **kwargs)
            return HttpResponseForbidden("أنت غير مخول لأداء هذا الإجراء.")
        return _wrapped_view
    return decorator

@login_required
def report_detail(request, report_id):
    
    report1 = get_object_or_404(Report, id=report_id)
    
    history_rows = build_history_rows(report1)
    
    try:
        inspectorreprot = InspectrReport.objects.get(report=report_id)
    except InspectrReport.DoesNotExist:
        inspectorreprot = None
    print(f"{inspectorreprot}")
    users = CustomUser.objects.all()
    form = InspectorReportForm()
    return render(request, 'core/reports/reportDetails.html', {
        'report': report1,
        'users': users,
        'history_rows': history_rows,
        'form' : form,
        'inspectorreprot':inspectorreprot
    })

def inspectorReport(request, report_id):
    if request.method == 'POST':
        user = request.user
        note = request.POST.get('note1', '').strip()
        form = InspectorReportForm(request.POST)
        reporton = Report.objects.get(pk=report_id)
        instance = form.save(commit=False)
        instance.inspector = request.user
        instance.report = reporton
        instance.save()
        reporton.complaint_status = 'Closed'   # عدّل قيمة الحالة حسب المشروع
        reporton.save()
        print('form is working')

        return redirect(report_detail , report_id)

# Create your views here.
def layout(request):
    return render(request, 'core/layout.html')


@login_required
def claim_report(request, report_id):
    user = request.user
    report = get_object_or_404(Report, id=report_id)
    if request.method != 'POST':
        return redirect('report_detail', report_id=report.id)


    if report.assigned_inspector is not None:
        report.assigned_inspector = user
        report.save()
        messages.warning(request, 'تم استلام البلاغ بالفعل.')
        return redirect('report_detail', report_id=report.id)

    try:
        report.claim(request.user)
        messages.success(request, 'تم استلام البلاغ وتحويل حالته إلى قيد المعالجة.')
    except Exception as e:
        messages.error(request, 'تعذر استلام البلاغ: %s' % str(e))
    return redirect('report_detail', report_id=report.id)



class CustomLoginView(LoginView):
    template_name = 'core/registrations/login.html'
    authentication_form = CustomLoginForm




def register_view(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()  # الفورم يعيّن الحقول كلها
            login(request, user)
            messages.success(request, "تم إنشاء الحساب وتسجيل الدخول بنجاح.")
            return redirect("home")
        else:
            messages.error(request, "فضلاً صحّح الأخطاء بالأسفل.")
    else:
        form = SignUpForm()

    return render(request, "core/registrations/register.html", {"form": form})

@login_required
def logout_view(request):
    if request.method == "POST":
        logout(request)
        messages.success(request, "تم تسجيل الخروج بنجاح.")
        return redirect("home")  
    
    return redirect("home")  # عدّلها حسب مشروعك

def home(request):    
    return render(request, 'core/home.html')

@login_required
def reports_home(request):

    reports = Report.objects.annotate(
        status_order=Case(
            When(complaint_status='Open', then=Value(1)),
            When(complaint_status='In Progress', then=Value(2)),
            When(complaint_status='Closed', then=Value(3)),
            default=Value(4),
            output_field=IntegerField(),
        )
    ).order_by('status_order', '-created_at')
    return render(request, 'core/reports/reportsHome.html', {'reports': reports,})

def redirect_complain(request, report_id):
    if request.method == 'POST':
        report = get_object_or_404(Report, id=report_id)
        user_id = request.POST.get('user')
        if not user_id:
            print("⚠️ No user selected.")
            return redirect('home')
        print(f'user id is : {user_id}')
        
        user = CustomUser.objects.get(pk=user_id)
        print(f"{user}")
        report.assigned_inspector = user
        report.save()
    return redirect('home')

FIELD_LABELS = {
    'license_number': 'رقم الرخصة',
    'subject_of_complaint': 'موضوع الشكوى',
    'location_of_complaint': 'موقع الشكوى',
    'details_of_complaint': 'تفاصيل الشكوى',
    'date_of_complaint': 'تاريخ الشكوى',
    'complainant_name': 'اسم المشتكي',
    'complainant_phone_number': 'هاتف المشتكي',
    'complaint_status': 'حالة الشكوى',
    'notes': 'ملاحظات',
}

ACTION_MAP = {'+': 'إنشاء', '~': 'تعديل', '-': 'حذف'}

@login_required
@permission_required('logsApp.change_report', raise_exception=True)
def edit_report(request, report_id):
    report = get_object_or_404(Report, id=report_id)
    # تحقق صلاحية التعديل: مفتش مستلم أو مشرف

    if request.method == 'POST':
        form = ReportForm(request.POST, instance=report)
        if form.is_valid():
            form.save()  # simple-history ينشئ نسخة ويحفظ history_user تلقائيًا
            return redirect('reports_home')
    else:
        form = ReportForm(instance=report)

    # الأحدث أولًا
    history = list(report.history.select_related('history_user').order_by('-history_date'))

    history_rows = []
    for i, current in enumerate(history):
        changes = []
        # قارن مقابل النسخة السابقة مباشرة (إن وجدت)
        if i + 1 < len(history):
            previous = history[i + 1]
            diff = current.diff_against(previous)
            for c in diff.changes:
                label = FIELD_LABELS.get(c.field, c.field)
                changes.append({'field': label, 'old': c.old, 'new': c.new})
        # لو أول نسخة (إنشاء) ما في مقارنة

        history_rows.append({
            'date': current.history_date,
            'user': current.history_user,  # قد تكون None إذا ما فيه request
            'action': ACTION_MAP.get(current.history_type, 'غير معروف'),
            'changes': changes,
        })

    return render(
        request,
        'core/reports/editReport.html',
        {'form': form, 'report': report, 'history_rows': history_rows}
    )

def reportform(request):
    if request.method == 'POST':
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.created_by = request.user
            report.complaint_status = 'Open'
            report.save()
            return redirect('reports_home')  
    else:
        form = ReportForm()
    return render(request, 'core/reports/reportform.html', {'form': form})
