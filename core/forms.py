from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import get_user_model
from .models import Report ,InspectrReport
from django import forms
import datetime
from django.forms import ModelForm
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password

class InspectorReportForm(forms.ModelForm):
    class Meta:
        model = InspectrReport
        fields = ['note1']
        labels = {
            'note1':'الملاحظة'
        }


User = get_user_model()
class SignUpForm(UserCreationForm):
    email = forms.EmailField(
        label=" البريد الخاص بل عمل" ,
        widget= forms.TextInput(attrs={ 'placeholder':' ادخل البريد الخاص بل عمل هنا ' }),
        )
    
    full_name  = forms.CharField(
        label="الاسم الكامل",
        required=False,
        widget=forms.TextInput(attrs={ 'placeholder':' ادخل اسمك الكامل هنا' })
        )
    
    password1 = forms.CharField(
        label="كلمة المرور",
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••'})
    )

    class Meta(UserCreationForm.Meta):
        model = User
    
        fields = ['username', 'email','phone']
    
        labels  = {'username': 'اسم المستخدم ','phone':'رقم الهاتف'}
        
        widgets = {
            'username' : forms.TextInput(attrs={'placeholder':'ادخل اسم المستخدم '}),
            'phone': forms.TextInput(attrs={'placeholder':'ادخل رقم الهاتف هنا'})
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields.pop('password2', None)
        self.fields.pop('first_name', None)
        self.fields.pop('last_name', None)
        # احذف أي حقول ما تبغاها تظهر:
        for name in ['password2', 'first_name', 'last_name',]:
            self.fields.pop(name, None)

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("هذا البريد مستخدم مسبقًا.")
        return email

    def clean(self):
        """
        نستخدم ModelForm.clean (بدلاً من UserCreationForm.clean) حتى نتجنب
        تحقق password1/password2 المدمج، ثم نتحقق من كلمة المرور هنا.
        """
        # استعمل ModelForm.clean (يتحقق من الحقول الفردية أولاً)
        cleaned_data = ModelForm.clean(self)

        password = cleaned_data.get("password1")
        if not password:
            raise ValidationError({"password1": "يرجى إدخال كلمة المرور."})

        # تحقق من قواعد قوة الباسورد الافتراضية في Django (إن وُجدت)
        try:
            validate_password(password, user=None)
        except ValidationError as e:
            # e.messages قد تكون قائمة برسائل الخطأ
            self.add_error('password1', e.messages)
        
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"].lower()
        # CustomUser عندك فيه full_name
        user.full_name  = self.cleaned_data.get("full_name", "").strip()
        if commit:
            user.save()
        return user


class CustomLoginForm(AuthenticationForm):
    username = forms.CharField(
        label="اسم المستخدم",
        widget=forms.TextInput(attrs={
            'class': 'input',
            'placeholder': 'ادخل اسم المستخدم'
        })
    )
    
    password = forms.CharField(
        label="كلمة المرور",
        widget=forms.PasswordInput(attrs={
            'class': 'input',
            'placeholder': '••••••••'
        })
    )

class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['license_number', 'subject_of_complaint','place_name','activity_type','area_name',
                  'details_of_complaint','date_of_complaint','complainant_name',
                  'complainant_phone_number','complaint_status','notes']
        labels = {
            'license_number': 'رقم الرخصة',
            'subject_of_complaint': 'موضوع الشكوى',
            'place_name': 'اسم المكان',
            'activity_type': 'نوع النشاط',
            'area_name': 'اسم المنطقة',
            'details_of_complaint': 'تفاصيل الشكوى',
            'date_of_complaint': 'تاريخ الشكوى',
            'complainant_name': 'اسم المشتكي',
            'complainant_phone_number': 'هاتف المشتكي',
            'complaint_status': 'حالة الشكوى',
            'notes': 'ملاحظات',}
        widgets = {
            'subject_of_complaint' : forms.Textarea(attrs={'class':'form-control', 'rows': 3}),
            'license_number' : forms.TextInput(attrs={'class':'form-control', 'placeholder': 'أدخل رقم الرخصة'}),
            'activity_type' : forms.TextInput(attrs={'class':'form-control', 'placeholder': 'أدخل نوع النشاط'}),
            'place_name' : forms.TextInput(attrs={'class':'form-control', 'placeholder': 'أدخل اسم المكان'}),
            'area_name' : forms.TextInput(attrs={'class':'form-control', 'placeholder': 'أدخل اسم المنطقة'}),
            'details_of_complaint': forms.Textarea(attrs={'class':'form-control', 'rows': 5, 'placeholder': 'أدخل تفاصيل الشكوى هنا...'}),
            'date_of_complaint': forms.DateInput(attrs={'class':'form-control', 'type': 'date', 'max': datetime.date.today().isoformat()}),
            'complainant_name' : forms.TextInput(attrs={'class':'form-control', 'placeholder': 'أدخل اسم المشتكي'}),
            'complainant_phone_number' : forms.TextInput(attrs={'class':'form-control', 'placeholder': 'أدخل رقم هاتف المشتكي'}),
            'complaint_status' : forms.Select(attrs={'class':'form-control', 'placeholder': 'أدخل حالة الشكوى'}),
            'notes': forms.Textarea(attrs={'class':'form-control', 'rows': 4, 'placeholder': 'أدخل ملاحظات إضافية هنا...'}),
        }
