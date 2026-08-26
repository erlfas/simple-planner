import json
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, Http404
from django.views.decorators.http import require_POST
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Column, Task
from .forms import RegisterForm, LoginForm

DEFAULT_COLUMNS = [
    {"name": "To Do", "order": 1, "color": "indigo"},
    {"name": "In Progress", "order": 2, "color": "amber"},
    {"name": "Done", "order": 3, "color": "emerald"},
]

def ensure_default_columns(user):
    if not Column.objects.filter(user=user).exists():
        for col in DEFAULT_COLUMNS:
            Column.objects.create(user=user, **col)

@login_required
def board_view(request):
    ensure_default_columns(request.user)
    columns = Column.objects.filter(user=request.user).prefetch_related('tasks').all()
    return render(request, 'kanban/board.html', {'columns': columns})

def register_view(request):
    if request.user.is_authenticated:
        return redirect('kanban:board')
        
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            ensure_default_columns(user)
            messages.success(request, 'Account created successfully!')
            return redirect('kanban:board')
    else:
        form = RegisterForm()
    return render(request, 'kanban/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('kanban:board')
        
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('kanban:board')
    else:
        form = LoginForm()
    return render(request, 'kanban/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def account_view(request):
    user = request.user
    tasks_count = Task.objects.filter(column__user=user).count()
    columns_count = Column.objects.filter(user=user).count()
    
    if request.method == 'POST':
        password_form = PasswordChangeForm(user, request.POST)
        if password_form.is_valid():
            user = password_form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password was successfully updated!')
            return redirect('kanban:account')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        password_form = PasswordChangeForm(user)

    context = {
        'user_detail': user,
        'tasks_count': tasks_count,
        'columns_count': columns_count,
        'password_form': password_form
    }
    return render(request, 'kanban/account.html', context)

@login_required
@require_POST
def task_create(request):
    try:
        if request.content_type == 'application/json':
            data = json.loads(request.body)
        else:
            data = request.POST

        title = data.get('title', '').strip()[:250]
        if not title:
            return JsonResponse({'success': False, 'error': 'Title is required'}, status=400)

        description = data.get('description', '').strip()
        priority = data.get('priority', 'medium').lower()
        if priority not in ['low', 'medium', 'high']:
            priority = 'medium'

        column_id = data.get('column_id')

        if column_id:
            column = get_object_or_404(Column, pk=column_id, user=request.user)
        else:
            ensure_default_columns(request.user)
            column = Column.objects.filter(user=request.user).first()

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
    except Http404:
        raise
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

@login_required
@require_POST
def task_move(request, task_id):
    try:
        data = json.loads(request.body)
        target_column_id = data.get('column_id')
        new_position = data.get('position', 0)

        task = get_object_or_404(Task, pk=task_id, column__user=request.user)
        target_column = get_object_or_404(Column, pk=target_column_id, user=request.user)

        task.column = target_column
        task.position = new_position
        task.save()

        return JsonResponse({'success': True})
    except Http404:
        raise
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

@login_required
@require_POST
def task_update(request, task_id):
    try:
        if request.content_type == 'application/json':
            data = json.loads(request.body)
        else:
            data = request.POST

        task = get_object_or_404(Task, pk=task_id, column__user=request.user)
        if 'title' in data:
            title = data['title'].strip()[:250]
            if title:
                task.title = title
        if 'description' in data:
            task.description = data['description'].strip()
        if 'priority' in data:
            priority = str(data['priority']).lower()
            if priority in ['low', 'medium', 'high']:
                task.priority = priority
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
    except Http404:
        raise
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

@login_required
@require_POST
def task_delete(request, task_id):
    try:
        task = get_object_or_404(Task, pk=task_id, column__user=request.user)
        task.delete()
        return JsonResponse({'success': True})
    except Http404:
        raise
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)
