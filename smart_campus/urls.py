from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from accounts.views import login_view, logout_view, dashboard_view, signup_view
from notifications.views import send_notification_view
from .views import home

urlpatterns = [
    path('', login_view, name='login'),          # LOGIN FIRST (default page)
    path('logout/', logout_view, name='logout'),
    path('signup/', signup_view, name='signup'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('send-notification/', send_notification_view, name='send_notification'),

    path('home/', home, name='home'),            # optional

    path('admin/', admin.site.urls),

    path('api/accounts/', include('accounts.urls')),
    path('api/attendance/', include('attendance.urls')),
    path('notifications/', include('notifications.urls')),
    path('food-court/', include('food_stall.urls')),
    path('campus/', include('campus_management.urls')),
    path('remedial/', include('remedial.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
