from django.db import models

# Create your models here.

class DairyOrder(models.Model):
    name=models.CharField(max_length=100)
    product=models.CharField(max_length=100)
    quantity=models.IntegerField()
    image=models.ImageField(upload_to='product_images/',null=True,blank=True)
    price=models.FloatField()

    def __str__(self):
        return f"{self.name}-{self.product}"

class User(models.Model):
    name=models.CharField(max_length=75)
    email=models.EmailField(unique=True)
    password=models.CharField(max_length=8)
    phone=models.CharField(max_length=12)

    def __str__(self):
        return self.name

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    total_amount = models.FloatField()
    status = models.CharField(max_length=20, default="Pending")

    # 🔹 Razorpay fields (NEW)
    razorpay_order_id = models.CharField(max_length=100, null=True, blank=True)
    razorpay_payment_id = models.CharField(max_length=100, null=True, blank=True)
    razorpay_signature = models.CharField(max_length=200, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)


class OrderItem(models.Model):
    order=models.ForeignKey(Order,on_delete=models.CASCADE)
    product=models.ForeignKey(DairyOrder,on_delete=models.CASCADE)
    quantity=models.IntegerField()
    price=models.FloatField()

    def total(self):
        return self.quantity * self.price