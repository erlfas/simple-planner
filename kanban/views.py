import json
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Column, Task

DEFAULT_COLUMNS = [
    {"name": "To Do", "order": 1, "color": "indigo"},
    {"name": "In Progress", "order": 2, "color": "amber"},
    {"name": "Done", "order": 3, "color": "emerald"},
]

def ensure_default_columns():
    if not Column.objects.exists():
        for col in DEFAULT_COLUMNS:
            Column.objects.create(**col)

def board_view(request):
    ensure_default_columns()
    columns = Column.objects.prefetch_related('tasks').all()
    return render(request, 'kanban/board.html', {'columns': columns})

@require_POST
def task_create(request):
    try:
        if request.content_type == 'application/json':
            data = json.loads(request.body)
        else:
            data = request.POST

        title = data.get('title', '').strip()
        if not title:
            return JsonResponse({'success': False, 'error': 'Title is required'}, status=400)

        description = data.get('description', '').strip()
        priority = data.get('priority', 'medium')
        column_id = data.get('column_id')

        if column_id:
            column = get_object_or_404(Column, pk=column_id)
        else:
            ensure_default_columns()
            column = Column.objects.first()

        task = Task.objects.create(
            title=title,
            description=description,
            priority=priority,
            column=column
        )

        return JsonResponse({
            'success': True,
            'task': {
                'id': task.id,
                'title': task.title,
                'description': task.description,
                'priority': task.priority,
                'column_id': task.column.id,
                'created_at': task.created_at.strftime('%b %d, %H:%M')
            }
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

@require_POST
def task_move(request, task_id):
    try:
        data = json.loads(request.body)
        target_column_id = data.get('column_id')
        new_position = data.get('position', 0)

        task = get_object_or_404(Task, pk=task_id)
        target_column = get_object_or_404(Column, pk=target_column_id)

        task.column = target_column
        task.position = new_position
        task.save()

        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

@require_POST
def task_update(request, task_id):
    try:
        if request.content_type == 'application/json':
            data = json.loads(request.body)
        else:
            data = request.POST

        task = get_object_or_404(Task, pk=task_id)
        if 'title' in data:
            task.title = data['title'].strip()
        if 'description' in data:
            task.description = data['description'].strip()
        if 'priority' in data:
            task.priority = data['priority']
        task.save()

        return JsonResponse({
            'success': True,
            'task': {
                'id': task.id,
                'title': task.title,
                'description': task.description,
                'priority': task.priority,
                'column_id': task.column.id,
            }
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

@require_POST
def task_delete(request, task_id):
    try:
        task = get_object_or_404(Task, pk=task_id)
        task.delete()
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)
