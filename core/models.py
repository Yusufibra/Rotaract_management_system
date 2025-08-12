from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
from django.conf import settings 

class User(AbstractUser):
    ROLE_CHOICES = [
        ('member', 'Member'),
        ('president', 'President'),
        ('secretary', 'Secretary'),
        ('admin', 'Admin'),
    ]
    role = models.CharField(
        max_length=20,
    choices=ROLE_CHOICES,
    blank=True,
    null=True,
    default= 'admin'
    )
    
    def save(self, *args, **kwargs):
        if self.role in ['admin', 'president', 'secretary']:
            self.is_staff = True  
        else:
            self.is_staff = False

        if self.role == 'admin':
            self.is_superuser = True  
        else:
            self.is_superuser = False

        super().save(*args, **kwargs)
    def __str__(self):
        return f"{self.username} ({self.role})"

class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    date = models.DateField()
    time = models.TimeField()
    location = models.CharField(max_length=200)
    coordinator = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.title} on {self.date}"
    
class Event(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    date = models.DateField()
    time = models.TimeField()
    location = models.CharField(max_length=200)

    def __str__(self):
        return self.title
    
    
class TRFDonation(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        default=1 )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    contributor_name = models.CharField(max_length=100)
    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.contributor_name} - {self.amount}"

User = get_user_model()

class SecretaryNote(models.Model):
    title = models.CharField(max_length=255)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.title
    


class Note(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class TRFDonation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - KES {self.amount}"
