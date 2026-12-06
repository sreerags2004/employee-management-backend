from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
class Department(models.Model):
    dpt_name = models.CharField(max_length=200)

class CustomUser(AbstractUser):
    user_type = models.IntegerField(default=1)
    status = models.IntegerField(default=0)
    department = models.ForeignKey(Department,on_delete=models.CASCADE,null=True, blank=True)
class TeamLead(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(default='nothing')

class Developer(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    course_completed = models.CharField(max_length=255, blank=True, null=True)
    certification = models.FileField(upload_to="certifications/", blank=True, null=True)    
    address = models.TextField(default='nothing')

