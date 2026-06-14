from django.db import models
from django.contrib.auth.models import User

# التصنيفات
class Category(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name

# المهام
class Task(models.Model):
    STATUS_CHOICES = [
        ('pending', 'غير مكتملة'),
        ('completed', 'مكتملة')
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
