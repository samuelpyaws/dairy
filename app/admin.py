from django.contrib import admin
from .models import DairyOrder,User,Order,OrderItem
# Register your models here.

admin.site.register(DairyOrder)
admin.site.register(User)
admin.site.register(Order)
admin.site.register(OrderItem)