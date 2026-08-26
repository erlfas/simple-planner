from django.db import models
from django.contrib.auth.models import User

class Column(models.Model):
    user = models.ForeignKey(User, related_name='columns', on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    order = models.PositiveIntegerField(default=0)
    color = models.CharField(max_length=30, default="slate")

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.name} ({self.user.username if self.user else 'Global'})"

class Task(models.Model):
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]

    title = models.CharField(max_length=250)
    description = models.TextField(blank=True, default='')
    column = models.ForeignKey(Column, related_name='tasks', on_delete=models.CASCADE)
    position = models.PositiveIntegerField(default=0)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['position', '-created_at']

    def __str__(self):
        return self.title
