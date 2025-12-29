from django.shortcuts import render,redirect
from django.http import HttpResponse
from .models import DairyOrder,User,Order,OrderItem
# Create your views here.
import razorpay
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt

def home(request):
    products=DairyOrder.objects.all()
    return render(request,"home.html",{"products":products})

def save_dairy(request):
    if request.method == "POST":
        name=request.POST.get("name")
        product=request.POST.get("product")
        quantity=request.POST.get("quantity")
        price=request.POST.get("price")

        print(f"Received order - Name: {name}, Product: {product}, Quantity: {quantity}, Price: {price}")

        DairyOrder.objects.create(
            name=name,
            product=product,
            quantity=quantity,
            price=price
        )

        return HttpResponse("Dairy order saved successfully!")
    return render(request, "register.html")

def product_list(request):
    products=DairyOrder.objects.all()
    for i in products:
        print(i.name,i.product,i.quantity,i.price,i.image)
    return render(request,"product_list.html",{"products":products})

def user_register(request):
    if request.method=="POST":
        username=request.POST.get("name")
        email=request.POST.get("email")
        password=request.POST.get("password")
        phone=request.POST.get("phone")
        print(f"user details: {username},{email},{password} {phone}")
        User.objects.create(
            name=username,
            email=email,
            password=password,
            phone=phone
        )
        return redirect('login')#after registration redirect to login page
    return render(request,"user_register.html")

def login(request):
    if request.method=="POST":
        email=request.POST.get("email")
        password=request.POST.get("password")
        print(f"login details: {email},{password}")
        try:
            user=User.objects.get(email=email,password=password)
            #store user session
            request.session['user_id']=user.id
            request.session['user_email']=user.email
            print(request.session['user_email'])
            return redirect('home')#after login redirect to home page
        except User.DoesNotExist:
            return render(request,"login.html",{"error":"Invalid credentials"})
    return render(request,"login.html")

def logout(request):
    #clear all session data
    request.session.flush()
    return redirect('login')

def add_to_cart(request,pid):
    cart=request.session.get('cart',{})
    #if product already in cart, increment quantity
    if str(pid) in cart:
        cart[str(pid)]+=1
    else:
        cart[str(pid)]=1

    request.session['cart']=cart
    print("current cart:",request.session['cart'])
    return redirect('cart')

def cart_page(request):
    cart=request.session.get('cart',{})
    items=[]
    total=0
    for pid,quantity in cart.items():
        product=DairyOrder.objects.get(id=pid)
        amount=product.price*quantity
        total+=amount
        items.append({
            'product':product,
            'quantity':quantity,
            'amount':amount
        })
    return render(request,'cart.html',{'items':items,'total':total})

def remove_from_cart(request,pid):
    cart=request.session.get('cart',{})
    if str(pid) in cart:
        del cart[str(pid)]
    request.session['cart']=cart
    return redirect('cart')

def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('cart')

    items = []
    total = 0

    for pid, quantity in cart.items():
        product = DairyOrder.objects.get(id=pid)
        amount = product.price * quantity
        total += amount
        items.append({
            'product': product,
            'quantity': quantity,
            'amount': amount
        })

    print(f"DEBUG: Cart total = {total}")
    print(f"DEBUG: Razorpay Key = {settings.RAZORPAY_KEY_ID}")
    
    # 🔹 Razorpay client
    try:
        client = razorpay.Client(
            auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
        )
        
        # 🔹 Create Razorpay Order (amount in paise)
        razorpay_order = client.order.create({
            "amount": int(total * 100),
            "currency": "INR",
            "payment_capture": "1",
            "notes": {
                "user_id": str(request.session.get('user_id'))
            }
        })
        
        print(f"DEBUG: Razorpay order created = {razorpay_order}")
        
    except Exception as e:
        print(f"ERROR creating Razorpay order: {e}")
        return render(request, 'checkout.html', {
            'items': items,
            'total': total,
            'error': f'Payment gateway error: {str(e)}'
        })

    return render(request, 'checkout.html', {
        'items': items,
        'total': total,
        'razorpay_order_id': razorpay_order['id'],
        'razorpay_key': settings.RAZORPAY_KEY_ID,
        'user': request.session.get('user_email', 'test@example.com')
    })

def place_order(request):
    if request.method == "POST":
        cart=request.session.get('cart',{})
        if not cart:
            return redirect('cart')  # If cart is empty, redirect to cart page
        user_id=request.session.get('user_id')
        user=User.objects.get(id=user_id)
        total=0
        for pid,quantity in cart.items():
            product=DairyOrder.objects.get(id=pid)
            amount=product.price*quantity
            total+=amount
        order=Order.objects.create(
            user=user,
            total_amount=total,
            status='Pending'
        )
        #save order items
        for pid,quantity in cart.items():
            product=DairyOrder.objects.get(id=pid)
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price
            )
        #clear cart
        request.session['cart']={}
        return render(request,'order_success.html',{'order':order})
    return redirect('cart')  # If not POST, redirect to cart page
def order_success(request):
    return render(request,'order_success.html')
def my_orders(request):
    user_id=request.session.get('user_id')
    orders=Order.objects.filter(user__id=user_id).order_by("-id")
    return render(request,'my_orders.html',{'orders':orders})

@csrf_exempt
def razorpay_success(request):
    if request.method == "POST":
        razorpay_order_id = request.POST.get("razorpay_order_id")
        razorpay_payment_id = request.POST.get("razorpay_payment_id")
        razorpay_signature = request.POST.get("razorpay_signature")

        cart = request.session.get('cart', {})
        user_id = request.session.get('user_id')
        user = User.objects.get(id=user_id)

        total = 0
        for pid, qty in cart.items():
            product = DairyOrder.objects.get(id=pid)
            total += product.price * qty

        # 🔹 Save order as PAID
        order = Order.objects.create(
            user=user,
            total_amount=total,
            status="Paid",
            razorpay_order_id=razorpay_order_id,
            razorpay_payment_id=razorpay_payment_id,
            razorpay_signature=razorpay_signature
        )

        for pid, qty in cart.items():
            product = DairyOrder.objects.get(id=pid)
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=qty,
                price=product.price
            )

        request.session['cart'] = {}

        return render(request, "order_success.html", {"order": order})
import razorpay
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def payment_success(request):
    if request.method == "POST":
        razorpay_payment_id = request.POST.get("razorpay_payment_id")
        razorpay_order_id = request.POST.get("razorpay_order_id")
        razorpay_signature = request.POST.get("razorpay_signature")
        
        cart = request.session.get('cart', {})
        user_id = request.session.get('user_id')
        
        if not user_id:
            return redirect('login')
            
        if not cart:
            return render(request, 'order_success.html', {
                'error': 'Your cart is empty'
            })

        # ✅ Verify signature
        client = razorpay.Client(auth=(
            settings.RAZORPAY_KEY_ID,
            settings.RAZORPAY_KEY_SECRET
        ))

        try:
            # Verify payment signature
            params_dict = {
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': razorpay_payment_id,
                'razorpay_signature': razorpay_signature
            }
            
            client.utility.verify_payment_signature(params_dict)
            
        except razorpay.errors.SignatureVerificationError as e:
            print(f"Signature verification failed: {e}")
            return render(request, 'payment_failed.html', {
                'error': 'Payment verification failed. Please contact support.'
            })
        except Exception as e:
            print(f"Error in payment verification: {e}")
            return render(request, 'payment_failed.html', {
                'error': 'Payment processing error.'
            })

        # ✅ Check if order already exists
        if Order.objects.filter(razorpay_order_id=razorpay_order_id).exists():
            order = Order.objects.get(razorpay_order_id=razorpay_order_id)
            return render(request, 'order_success.html', {'order': order})

        # ✅ Get user and create order
        try:
            user = User.objects.get(id=user_id)
            
            # Calculate total from cart
            total = 0
            for pid, qty in cart.items():
                product = DairyOrder.objects.get(id=pid)
                total += product.price * qty

            # ✅ Save order
            order = Order.objects.create(
                user=user,
                total_amount=total,
                status="Paid",
                razorpay_order_id=razorpay_order_id,
                razorpay_payment_id=razorpay_payment_id,
                razorpay_signature=razorpay_signature
            )

            # ✅ Save order items
            for pid, qty in cart.items():
                product = DairyOrder.objects.get(id=pid)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=qty,
                    price=product.price
                )

            # ✅ Clear cart
            request.session['cart'] = {}
            if 'cart_total' in request.session:
                del request.session['cart_total']
            if 'razorpay_order_id' in request.session:
                del request.session['razorpay_order_id']

            return render(request, 'order_success.html', {'order': order})
            
        except Exception as e:
            print(f"Error creating order: {e}")
            return render(request, 'payment_failed.html', {
                'error': 'Failed to create order. Please contact support.'
            })

    return redirect("checkout")

def test_payment(request):
    """Simple test view to check Razorpay integration"""
    client = razorpay.Client(
        auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
    )
    
    try:
        # Create a test order for ₹1
        order = client.order.create({
            "amount": 100,  # 1 rupee in paise
            "currency": "INR",
            "payment_capture": "1"
        })
        
        print(f"Test order created: {order}")
        
        return render(request, 'test_payment.html', {
            'order_id': order['id'],
            'key': settings.RAZORPAY_KEY_ID
        })
        
    except Exception as e:
        return HttpResponse(f"<h3>Razorpay Error:</h3><pre>{str(e)}</pre>")