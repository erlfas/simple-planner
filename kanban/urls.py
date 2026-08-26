from django.urls import path
from . import views

app_name = 'kanban'

urlpatterns = [
    path('', views.board_view, name='board'),
    path('tasks/create/', views.task_create, name='task_create'),
    path('tasks/<int:task_id>/move/', views.task_move, name='task_move'),
    path('tasks/<int:task_id>/update/', views.task_update, name='task_update'),
    path('tasks/<int:task_id>/delete/', views.task_delete, name='task_delete'),
]
