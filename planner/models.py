from django.db import models

# Create your models here.
from django.contrib.auth.models import User
from django.utils import timezone


class Subject(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def progress_percentage(self):
        total = self.task_set.count()
        completed = self.task_set.filter(status='Completed').count()
        if total == 0:
            return 0
        return int((completed / total) * 100)

    def __str__(self):
        return self.name
    
class Task(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    deadline = models.DateField()
    
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Paused', 'Paused'),
        ('Completed', 'Completed'),
    ]

    PRIORITY_CHOICES = [
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
    ]



    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)
    total_seconds = models.IntegerField(default=0)  # 🔥 accumulated time
    title = models.CharField(max_length=200)
    deadline = models.DateField()
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES)
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='Pending')
    hours_studied = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
   


    def __str__(self):
        return self.title
    
    

    def formatted_duration(self):
        total = self.total_seconds or 0

        hours = total // 3600
        minutes = (total % 3600) // 60
        seconds = total % 60

        if hours > 0:
            return f"{hours} hr {minutes} min"
        elif minutes > 0:
            return f"{minutes} min"
        else:
            return f"{seconds} sec"