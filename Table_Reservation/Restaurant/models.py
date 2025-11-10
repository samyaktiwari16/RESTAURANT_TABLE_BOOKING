from django.db import models
from django.core.validators import MinValueValidator

class Category(models.Model):    
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class MenuItem(models.Model):

    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='menu/',null=True,blank=True)  
    price = models.DecimalField(max_digits=6, decimal_places=2)
    category = models.ForeignKey(Category, related_name='items', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
        
class Reservation(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    fullname = models.CharField(max_length=100)
    phone = models.CharField(max_length=10)
    time = models.TimeField()
    date = models.DateField()
    number_of_people = models.PositiveIntegerField(default=1,validators=[MinValueValidator(1)])
    message = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    payment_status = models.CharField(max_length=20, default='pending')
    stripe_payment_intent = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):   
        return f"{self.fullname} - {self.date} at {self.time} reservation for table is {self.status} and payment is {'Paid' if self.payment_status else 'Unpaid'}"
        