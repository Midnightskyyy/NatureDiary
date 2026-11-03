from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),

    # Маршруты для входа и выхода
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    # Исправленный logout: перенаправляет на /login/ после выхода
    path('logout/', auth_views.LogoutView.as_view(next_page='/login/'), name='logout'),
]

# Настройка для отображения картинок (аватарок, фото) при разработке
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)