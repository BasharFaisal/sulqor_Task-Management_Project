from django.urls import path
from . import views
from .views import delete_account_view

urlpatterns = [
    path('', views.login_view, name='home'),        # الصفحة الرئيسية تفتح تسجيل الدخول
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('task/create/', views.task_create, name='task_create'),
    path('task/update/<int:task_id>/', views.task_update, name='task_update'),
    path('task/delete/<int:task_id>/', views.task_delete, name='task_delete'),
    path('delete-account/', delete_account_view, name='delete_account'),
    path("profile/", views.profile, name="profile"),
    path('change-password/', views.change_password, name='change_password'),
]
