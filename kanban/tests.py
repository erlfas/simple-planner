from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
import json
from .models import Column, Task

class KanbanAuthTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user_a = User.objects.create_user(username='usera', email='usera@example.com', password='Password123!')
        self.user_b = User.objects.create_user(username='userb', email='userb@example.com', password='Password123!')

    def test_unauthenticated_user_redirected_to_login(self):
        response = self.client.get(reverse('kanban:board'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_user_registration_with_email(self):
        response = self.client.post(reverse('kanban:register'), {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!'
        })
        self.assertEqual(response.status_code, 302)
        new_user = User.objects.filter(username='newuser').first()
        self.assertIsNotNone(new_user)
        self.assertEqual(new_user.email, 'newuser@example.com')

    def test_user_registration_duplicate_email_rejected(self):
        response = self.client.post(reverse('kanban:register'), {
            'username': 'anotheruser',
            'email': 'usera@example.com',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!'
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='anotheruser').exists())

    def test_user_login_with_username_and_board_creation(self):
        response = self.client.post(reverse('kanban:login'), {
            'username': 'usera',
            'password': 'Password123!'
        })
        self.assertEqual(response.status_code, 302)
        
        board_res = self.client.get(reverse('kanban:board'))
        self.assertEqual(board_res.status_code, 200)
        self.assertEqual(Column.objects.filter(user=self.user_a).count(), 3)

    def test_user_login_with_email(self):
        response = self.client.post(reverse('kanban:login'), {
            'username': 'usera@example.com',
            'password': 'Password123!'
        })
        self.assertEqual(response.status_code, 302)
        board_res = self.client.get(reverse('kanban:board'))
        self.assertEqual(board_res.status_code, 200)

    def test_account_view_and_password_change(self):
        self.client.login(username='usera', password='Password123!')
        response = self.client.get(reverse('kanban:account'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'usera')
        self.assertContains(response, 'usera@example.com')

        # Change password
        post_data = {
            'old_password': 'Password123!',
            'new_password1': 'NewPass123!#',
            'new_password2': 'NewPass123!#'
        }
        response = self.client.post(reverse('kanban:account'), post_data)
        self.assertEqual(response.status_code, 302)
        self.user_a.refresh_from_db()
        self.assertTrue(self.user_a.check_password('NewPass123!#'))

    def test_task_user_isolation(self):
        # Setup columns for user A and user B
        self.client.login(username='usera', password='Password123!')
        self.client.get(reverse('kanban:board'))
        col_a = Column.objects.filter(user=self.user_a).first()

        self.client.logout()

        self.client.login(username='userb', password='Password123!')
        self.client.get(reverse('kanban:board'))
        col_b = Column.objects.filter(user=self.user_b).first()

        # User B creates task
        task_b = Task.objects.create(title="User B Task", column=col_b)

        # User A logs in and attempts to update User B's task -> should be 404
        self.client.logout()
        self.client.login(username='usera', password='Password123!')

        response = self.client.post(
            reverse('kanban:task_update', kwargs={'task_id': task_b.id}),
            data=json.dumps({'title': 'Hacked Title'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 404)
        task_b.refresh_from_db()
        self.assertEqual(task_b.title, "User B Task")
