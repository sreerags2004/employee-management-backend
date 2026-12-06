from django.db import models
from django.utils import timezone
from users.models import *
# Create your models here.
class Project(models.Model):
    project_name = models.CharField(max_length=250)
    description = models.TextField()
    requirement = models.FileField(upload_to='requirement/')
    client_name = models.CharField(max_length=250,null=True)
    client_detail = models.TextField(null=True)
    teamlead = models.ForeignKey(TeamLead,on_delete=models.CASCADE,null=True)
    startdate = models.DateField(null=False)
    enddate = models.DateField(null=False)
    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]
    status = models.CharField(max_length=100,choices=STATUS_CHOICES,default='not_started')

class Notification(models.Model):
    user = models.ForeignKey(CustomUser,on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(default=timezone.now) 
    is_read = models.BooleanField(default=False)

class TeamleadDevRel(models.Model):
    teamlead = models.ForeignKey(TeamLead,on_delete=models.CASCADE)
    developer = models.ForeignKey(Developer,on_delete=models.CASCADE)
    department = models.ForeignKey(Department,on_delete=models.CASCADE,null=True)


class Module(models.Model):
    module_name = models.CharField(max_length=250)
    developer = models.ForeignKey(Developer,on_delete=models.CASCADE,null=True) 
    description = models.TextField()
    requirement = models.FileField(upload_to='module_req/',)
    project = models.ForeignKey(Project,on_delete=models.CASCADE)
    startdate = models.DateField(null=False,)
    enddate = models.DateField(null=False)
    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]
    status = models.CharField(max_length=100,choices=STATUS_CHOICES,default='not_started')

class Progress(models.Model):
    project = models.ForeignKey(Project,on_delete=models.CASCADE,null=True,blank=True)
    module = models.ForeignKey(Module,on_delete=models.CASCADE,null=True,blank=True)
    submit_date = models.DateField(null=False)    
    submit_progress = models.FileField(upload_to='progress/')
    user = models.ForeignKey(CustomUser,on_delete=models.CASCADE)
    submit_description = models.TextField()
    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('delayed','Delayed'),
        ('completed', 'Completed'),
    ]    
    status = models.CharField(max_length=100,choices=STATUS_CHOICES,default='in_progress')
