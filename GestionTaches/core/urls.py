from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),

    path('account/', views.account, name='account'),
    path('account/update/', views.update_account, name='update_account'),
    path('account/password/', views.update_account_password, name='update_account_password'),
    path('account/status/', views.update_account_status, name='update_account_status'),

    path('my/projects/', views.my_projects, name='my_projects'),
    path('my/projects/<int:pk>/', views.my_project_detail, name='my_project_detail'),
    path('my/tasks/', views.my_tasks, name='my_tasks'),
    path('my/tasks/<int:pk>/', views.my_task_detail, name='my_task_detail'),
    path('my/tasks/<int:pk>/update/', views.update_my_task, name='update_my_task'),

    path('projects/', views.projects_list, name='projects_list'),
    path('projects/<int:pk>/', views.project_detail, name='project_detail'),
    path('projects/<int:pk>/delete/', views.delete_project, name='delete_project'),
    path('projects/<int:pk>/details/', views.update_project_details, name='update_project_details'),
    path('projects/<int:pk>/dates/', views.update_project_dates, name='update_project_dates'),
    path('projects/<int:pk>/assignees/', views.update_project_assignees, name='update_project_assignees'),
    path('projet/ajouter/', views.ajouter_projet, name='ajouter_projet'),

    path('tasks/', views.tasks_list, name='tasks_list'),
    path('tasks/<int:pk>/', views.task_detail, name='task_detail'),
    path('tasks/<int:pk>/update/', views.update_task, name='update_task'),
    path('tasks/<int:pk>/delete/', views.delete_task, name='delete_task'),
    path('ajouter/', views.ajouter_tache, name='ajouter_tache'),

    path('users/', views.users_list, name='users_list'),
    path('users/add/', views.add_user, name='add_user'),
    path('users/<int:pk>/', views.user_detail, name='user_detail'),
    path('users/<int:pk>/update/', views.update_user, name='update_user'),
    path('users/<int:pk>/password/', views.update_user_password, name='update_user_password'),
    path('users/<int:pk>/status/', views.update_user_status, name='update_user_status'),
    path('users/<int:pk>/delete/', views.delete_user, name='delete_user'),
]
