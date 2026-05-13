from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('set-language/', views.set_language, name='set_language'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('trips/', views.trip_list, name='trip_list'),
    path('trips/add/', views.trip_add, name='trip_add'),
    path('trips/<int:pk>/edit/', views.trip_edit, name='trip_edit'),
    path('trips/<int:pk>/delete/', views.trip_delete, name='trip_delete'),
    path('trips/<int:pk>/start/', views.trip_start, name='trip_start'),
    path('trips/<int:pk>/complete/', views.trip_complete, name='trip_complete'),
    path('earnings/', views.earnings, name='earnings'),
    path('weather/', views.weather, name='weather'),
    path('emergency/', views.emergency, name='emergency'),
    path('emergency/<int:pk>/resolve/', views.resolve_alert, name='resolve_alert'),
    path('maintenance/', views.maintenance, name='maintenance'),
    path('profile/', views.profile, name='profile'),
    path('api/weather/', views.api_weather, name='api_weather'),
]
