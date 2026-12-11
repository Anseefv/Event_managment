from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.

class CustomUser(AbstractUser):

    ROLE_OPTIONS=[

        ('admin','admin'),
        ('supervisor','supervisor'),
        ('employee','employee')

    ]
    email=models.EmailField(unique=True)

    role=models.CharField(max_length=30,choices=ROLE_OPTIONS,default='employee')
    phone=models.CharField(max_length=13,unique=True)
    
    

    def __str__(self):
        return self.username

    

class Profile(models.Model):

    age=models.PositiveIntegerField()
    photo=models.ImageField(upload_to='user_photo',null=True)
    owner=models.OneToOneField(CustomUser,on_delete=models.CASCADE,related_name='profile')
    working_time=models.DecimalField(max_digits=5,decimal_places=2,default=9)
    wage=models.DecimalField(max_digits=10,decimal_places=2,default=0)
    over_time_wage=models.DecimalField(max_digits=10,decimal_places=2,default=0)

class PendingList(models.Model):

    STATUS_OPTIONS=[
        ("rejected","rejected"),
        ("pending","pending"),
    ]


    start_date=models.DateField()
    start_time=models.TimeField()
    stop_date=models.DateField()
    stop_time=models.TimeField()
    break_time=models.DecimalField(max_digits=5,decimal_places=2,)
    status=models.CharField(max_length=30,choices=STATUS_OPTIONS,default="pending")
    employee=models.ForeignKey(CustomUser,on_delete=models.CASCADE)

    def __str__(self):
        return self.employee.username
    

class MainTable(models.Model):

    start_date=models.DateField()
    start_time=models.TimeField()
    stop_date=models.DateField()
    stop_time=models.TimeField()
    duration=models.DecimalField(max_digits=6,decimal_places=2)
    working_time=models.DecimalField( max_digits=6,decimal_places=2)
    over_time=models.DecimalField(max_digits=6,decimal_places=2)
    amount=models.DecimalField(max_digits=10,decimal_places=2)
    owner=models.ForeignKey(Profile,on_delete=models.CASCADE,related_name="maintable")
