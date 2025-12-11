from .views import CustomLoginView
from django.urls import path
from django.contrib.auth.views import LoginView
from . import views 
urlpatterns = [
    path('', views.layout, name='layout'),
    path('home/', views.home, name='home'),

    # reports app urls
    path('reports/', views.reportform, name='reportform'),
    path('reports/home/', views.reports_home, name='reports_home'),
    path('editreport/<int:report_id>/', views.edit_report, name='edit_report'),
    path("logout/", views.logout_view, name="logout"),
    path('login/', CustomLoginView.as_view(), name='login'),
    path("register/", views.register_view, name="register"),
    path('reports/<int:report_id>/', views.report_detail, name='report_detail'),
    path('reports/<int:report_id>/inspectorReportSbimut/',views.inspectorReport, name="inspector_Report"),
    path('reports/<int:report_id>/claim/', views.claim_report, name='claim_report'),
    path('redirect/<int:report_id>',views.redirect_complain, name="redirect_complain")
]

