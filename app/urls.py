from django.urls import path
from app import views

urlpatterns = [
    path('', views.home, name='home'),
    path('save/', views.save_dairy, name='save_dairy'),
    path('product_list/', views.product_list, name='product_list'),
    path('user_register/', views.user_register, name='user_register'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),   
    #cart
    path('add_to_cart/<int:pid>/',views.add_to_cart,name='add_to_cart'),
    path('cart/',views.cart_page,name='cart'),
    path('remove_from_cart/<int:pid>/',views.remove_from_cart,name='remove_from_cart'),
    path('checkout/',views.checkout,name='checkout'),
    
    path('order_success/',views.order_success,name='order_success'),
    path('my_orders/',views.my_orders,name='my_orders'),
    path('razorpay_success/', views.razorpay_success, name='razorpay_success'),
    path("checkout/", views.checkout, name="checkout"),
    path("payment-success/", views.payment_success, name="payment_success"),

]
