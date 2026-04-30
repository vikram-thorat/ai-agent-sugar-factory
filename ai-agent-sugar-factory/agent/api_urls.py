# agent/api_urls.py
from django.urls import path
from . import api_views
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

urlpatterns = [
    # existing endpoints
    path('farmer/', api_views.api_farmer_detail, name='api_farmer_detail'),
    path('cane_registration/', api_views.api_cane_registration, name='api_cane_registration'),
    path('cane_tonnage/', api_views.api_cane_tonnage, name='api_cane_tonnage'),
    path('tonnage_detail/', api_views.tonnage_detail, name='tonnage_detail'),
    path('cane_bill_details/', api_views.api_cane_bill_details, name='api_cane_bill_details'),
    path('compost_sale/', api_views.api_compost_sale_details, name='api_compost_sale_details'),
    path('free_sugar_status/', api_views.api_free_sugar_status, name='api_free_sugar_status'),
    path('sugar_lift_history/', api_views.api_sugar_lift_history, name='api_sugar_lift_history'),
    path('get_farmer_cd/', api_views.api_get_farmer_cd, name='api_get_farmer_cd'),
    path('app_version/', api_views.api_app_version, name='api_app_version'),
    path('ht_app_version/', api_views.ht_app_version, name='ht_app_version'),

    # JWT endpoints
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('token/verify/', TokenVerifyView.as_view(), name='token_verify'),

    # Custom logins
    path('token/login_farmer/', api_views.token_login_farmer, name='token_login_farmer'),
    path('token_login_ht/', api_views.token_login_ht, name='token_login_ht'),

    # Logout / blacklist
    path('token/logout/', api_views.api_logout_blacklist, name='api_logout'),

    path("notices/", api_views.api_notices, name="api_notices"),

    path("register_device_token/", api_views.register_device_token, name="register_device_token"),

    path('ht_tonnage/', api_views.ht_tonnage, name='ht_tonnage'),
    

    path('get_seasons/', api_views.get_seasons, name='get_seasons'),

    path("ht_diesel_summary/", api_views.ht_diesel_summary, name="ht_diesel_summary"),

    path("ht_number_taking/", api_views.ht_number_taking, name="ht_number_taking"),

    path("get_current_season_dates/", api_views.get_current_season_dates, name="get_current_season_dates"),

    path("ht_billing/", api_views.api_ht_billing, name="api_ht_billing"),



]

