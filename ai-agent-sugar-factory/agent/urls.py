from django.contrib import admin
from django.urls import path, include
from agent import views
from django.conf import settings
from django.conf.urls.static import static
from . import views


urlpatterns = [
   
    path('', views.login_view, name='login'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('ask/', views.ask_view, name='ask'),
    path("logout/", views.logout_view, name="logout"),
    path('farmer-login/', views.login_view, name='farmer_login'),
    path('login/', views.login_view, name='login'),
    path('transporter/login/', views.transporter_login, name='transporter_login'),
    path('transporter/dashboard/', views.transporter_dashboard, name='transporter_dashboard'),
    path('transporter-dashboard/', views.transporter_dashboard, name='transporter_dashboard'),
    path('employee-dashboard/', views.employee_dashboard, name='employee_dashboard'),
    path('login-transporter/', views.transporter_login, name='transporter_login'),
    path('login-employee/', views.employee_login, name='employee_login'),
    path("employee-dashboard/", views.employee_dashboard, name="employee_dashboard"),
    path('api/', include('agent.api_urls'))

    
] 

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])