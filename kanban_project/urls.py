from django.contrib import admin
from django.urls import path, include
from kanban import views as kanban_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', kanban_views.login_view, name='login'),
    path('', include('kanban.urls')),
]
