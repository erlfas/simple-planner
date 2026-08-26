from django.contrib import admin
from .models import Column, Task

@admin.register(Column)
class ColumnAdmin(admin.ModelAdmin):
    list_display = ('name', 'order', 'color')
    ordering = ('order',)

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'column', 'priority', 'created_at', 'updated_at')
    list_filter = ('column', 'priority')
    search_fields = ('title', 'description')
