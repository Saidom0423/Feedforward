from django.db import models
from django.contrib.auth.models import AbstractUser

# Custom User
class User(AbstractUser):
    ROLE_CHOICES = (
        ('donor', 'Donor'),
        ('ngo', 'NGO'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    location = models.CharField(max_length=255)
    verified = models.BooleanField(default=False)


# Food Listing
class Food(models.Model):
    STATUS_CHOICES = (
        ('available', 'Available'),
        ('requested', 'Requested'),
        ('picked', 'Picked'),
        ('completed', 'Completed'),
    )

    title = models.CharField(max_length=255)
    description = models.TextField()
    quantity = models.IntegerField()
    expiry_time = models.DateTimeField()
    location = models.CharField(max_length=255)
    donor = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    created_at = models.DateTimeField(auto_now_add=True)


# Request Model
class Request(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('completed', 'Completed'),
    )

    food = models.ForeignKey(Food, on_delete=models.CASCADE)
    ngo = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)