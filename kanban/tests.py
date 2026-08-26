from django.test import TestCase, Client
from django.urls import reverse
import json
from .models import Column, Task

class KanbanBoardTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_board_view_creates_default_columns(self):
        response = self.client.get(reverse('kanban:board'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Column.objects.count(), 3)
        column_names = list(Column.objects.values_list('name', flat=True))
        self.assertIn("To Do", column_names)
        self.assertIn("In Progress", column_names)
        self.assertIn("Done", column_names)

    def test_task_create_api(self):
        # Trigger board view to initialize columns
        self.client.get(reverse('kanban:board'))
        column = Column.objects.first()

        payload = {
            'title': 'Test Kanban Task',
            'description': 'Description for testing',
            'priority': 'high',
            'column_id': column.id
        }

        response = self.client.post(
            reverse('kanban:task_create'),
            data=json.dumps(payload),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['task']['title'], 'Test Kanban Task')
        self.assertEqual(Task.objects.count(), 1)

    def test_task_move_api(self):
        self.client.get(reverse('kanban:board'))
        todo_col = Column.objects.get(name="To Do")
        done_col = Column.objects.get(name="Done")

        task = Task.objects.create(
            title="Move Me",
            column=todo_col,
            priority="medium"
        )

        payload = {'column_id': done_col.id, 'position': 0}
        response = self.client.post(
            reverse('kanban:task_move', kwargs={'task_id': task.id}),
            data=json.dumps(payload),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)
        task.refresh_from_db()
        self.assertEqual(task.column.id, done_col.id)

    def test_task_update_api(self):
        self.client.get(reverse('kanban:board'))
        col = Column.objects.first()
        task = Task.objects.create(title="Old Title", column=col)

        payload = {
            'title': 'New Updated Title',
            'description': 'Updated description',
            'priority': 'low'
        }
        response = self.client.post(
            reverse('kanban:task_update', kwargs={'task_id': task.id}),
            data=json.dumps(payload),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)
        task.refresh_from_db()
        self.assertEqual(task.title, 'New Updated Title')
        self.assertEqual(task.description, 'Updated description')
        self.assertEqual(task.priority, 'low')

    def test_task_delete_api(self):
        self.client.get(reverse('kanban:board'))
        col = Column.objects.first()
        task = Task.objects.create(title="Delete Me", column=col)

        response = self.client.post(
            reverse('kanban:task_delete', kwargs={'task_id': task.id}),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Task.objects.count(), 0)
