from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'),name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('add-subject/', views.add_subject, name='add_subject'),
    path('add-task/', views.add_task, name='add_task'),
    path('edit-task/<int:id>/', views.edit_task, name='edit_task'),
    path('delete-task/<int:id>/', views.delete_task, name='delete_task'),
    path('', views.home, name='home'),
    path('profile/', views.profile, name='profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('register/', views.register, name='register'),
    path('start-task/<int:task_id>/', views.start_task, name='start_task'),
    path('complete-task/<int:task_id>/', views.complete_task, name='complete_task'),
    path('pause-task/<int:task_id>/', views.pause_task, name='pause_task'),
]