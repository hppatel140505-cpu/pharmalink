from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from functools import wraps
from orders.models import Order

def delivery_required(view_func):
    @wraps(view_func)
    @login_required(login_url='delivery_login')
    def _wrapped_view(request, *args, **kwargs):
        try:
            if request.user.profile.role == 'delivery':
                return view_func(request, *args, **kwargs)
            messages.error(request, "Access denied. Only authorized delivery personnel can access this dashboard.")
            return redirect('delivery_login')
        except AttributeError:
            messages.error(request, "Access denied. No active profile found.")
            return redirect('delivery_login')
    return _wrapped_view

def delivery_login(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(request, username=u, password=p)
        if user is not None:
            if hasattr(user, 'profile') and user.profile.role == 'delivery':
                login(request, user)
                return redirect('delivery_dashboard')
            else:
                messages.error(request, "This account is not a delivery person.")
        else:
            messages.error(request, "Invalid username or password.")
    return render(request, 'delivery/login.html')

def delivery_logout(request):
    logout(request)
    return redirect('delivery_login')

def delivery_signup(request):
    from django.contrib.auth.models import User
    from accounts.models import Profile
    if request.method == 'POST':
        u = request.POST.get('username')
        e = request.POST.get('email')
        p = request.POST.get('password')
        cp = request.POST.get('confirm_password')
        phone = request.POST.get('phone')
        
        if p != cp:
            messages.error(request, "Passwords do not match.")
        elif User.objects.filter(username=u).exists():
            messages.error(request, "Username already exists.")
        else:
            user = User.objects.create_user(username=u, email=e, password=p)
            Profile.objects.create(user=user, role='delivery', phone=phone, is_approved=True)
            messages.success(request, "Account created successfully! Please log in.")
            return redirect('delivery_login')
            
    return render(request, 'delivery/signup.html')

@delivery_required
def delivery_dashboard(request):
    assigned_orders = Order.objects.filter(delivery_person=request.user).order_by('-updated_at')
    active_orders = assigned_orders.exclude(status__in=['completed', 'cancelled'])
    completed_orders = assigned_orders.filter(status='completed')
    
    context = {
        'active_orders': active_orders,
        'completed_orders': completed_orders,
    }
    return render(request, 'delivery/dashboard.html', context)

@delivery_required
def delivery_order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, delivery_person=request.user)
    return render(request, 'delivery/order_detail.html', {'order': order})

@delivery_required
def update_delivery_status(request, order_id):
    order = get_object_or_404(Order, id=order_id, delivery_person=request.user)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'out_for_delivery':
            order.status = 'out_for_delivery'
            order.save()
            messages.success(request, f"Order #{order.id} status updated to Out for Delivery.")
        elif action == 'completed':
            order.status = 'completed'
            order.save()
            messages.success(request, f"Order #{order.id} marked as Delivered.")
    return redirect('delivery_order_detail', order_id=order.id)
