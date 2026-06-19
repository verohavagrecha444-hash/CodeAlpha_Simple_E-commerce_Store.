from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.db import IntegrityError
from .models import Product, Order

def home(request):
    return render(request, 'index.html')

def store_view(request):
    products = Product.objects.all()
    return render(request, 'store.html', {'products': products})

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'product.html', {'product': product})

def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        try:
            user = User.objects.create_user(username=username, email=email, password=password)
            return redirect('login')
        except IntegrityError:
            return render(request, 'register.html', {'error': 'Username or Email already exists!'})
    return render(request, 'register.html')

def login_view(request):
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']
        
        # Django uses username for login by default, so we find the user by email first
        try:
            user_obj = User.objects.get(email=email)
            user = authenticate(request, username=user_obj.username, password=password)
            if user is not None:
                auth_login(request, user)
                return redirect('store')
        except User.DoesNotExist:
            pass
            
        return render(request, 'login.html', {'error': 'Invalid email or password!'})
    return render(request, 'login.html')

def logout_view(request):
    auth_logout(request)
    return redirect('home')

def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})
    pid = str(product_id)
    cart[pid] = cart.get(pid, 0) + 1
    request.session['cart'] = cart
    return redirect('store')

def view_cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0
    for pid, quantity in cart.items():
        try:
            product = Product.objects.get(id=int(pid))
            item_total = float(product.price) * quantity
            total += item_total
            cart_items.append({
                'name': product.name,
                'price': float(product.price),
                'quantity': quantity,
                'item_total': item_total
            })
        except Product.DoesNotExist:
            pass
    return render(request, 'cart.html', {'cart_items': cart_items, 'total': total})

def clear_cart(request):
    if 'cart' in request.session:
        del request.session['cart']
    return redirect('view_cart')

def checkout(request):
    if not request.user.is_authenticated:
        return redirect('login')
        
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('store')
        
    total = 0
    for pid, quantity in cart.items():
        try:
            product = Product.objects.get(id=int(pid))
            total += float(product.price) * quantity
        except Product.DoesNotExist:
            pass
            
    order = Order.objects.create(user=request.user, total_price=total)
    del request.session['cart']
    
    return render(request, 'checkout_success.html', {'order_id': order.id})