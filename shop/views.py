from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Sum
from datetime import date
from inventory.models import Medicine, Stock
from orders.models import Order, OrderItem
from .cart import Cart

from functools import wraps

def customer_required(view_func):
    """
    Decorator for views that checks if the user is logged in and
    has a profile with the 'customer' role.
    """
    @wraps(view_func)
    @login_required(login_url='shop_login')
    def _wrapped_view(request, *args, **kwargs):
        try:
            if request.user.profile.role == 'customer':
                return view_func(request, *args, **kwargs)
            messages.error(request, "Access denied. This area is reserved for customers/shop owners.")
            return redirect('shop_login')
        except AttributeError:
            messages.error(request, "Access denied. No active customer profile found.")
            return redirect('shop_login')
    return _wrapped_view


def shop_home(request):
    medicines = Medicine.objects.all().order_by('-created_at')
    return render(request, 'shop/home.html', {'medicines': medicines})

def medicines_list(request):
    medicines = Medicine.objects.all().order_by('name')
    return render(request, 'shop/medicines.html', {'medicines': medicines})


# ─── Cart Views ──────────────────────────────────────────────────────────────

@customer_required
def cart_add(request, medicine_id):
    cart = Cart(request)
    medicine = get_object_or_404(Medicine, id=medicine_id)
    
    qty = 1
    override = False
    if request.method == 'POST':
        try:
            qty = int(request.POST.get('quantity', 1))
            if qty <= 0:
                qty = 1
        except ValueError:
            qty = 1
        override = request.POST.get('override', 'False') == 'True'
            
    # Check if stock is available
    available_stock = medicine.total_stock
    # Check if cart already has some qty
    cart_item = cart.cart.get(str(medicine.id))
    existing_qty = cart_item['quantity'] if cart_item else 0
    
    # Calculate target validation quantity
    check_qty = qty if override else (existing_qty + qty)
    
    if available_stock < check_qty:
        messages.warning(
            request, 
            f"Cannot set requested quantity for {medicine.name}. Only {available_stock} units in stock."
            if override else
            f"Cannot add requested quantity for {medicine.name}. Only {available_stock} units in stock, and you already have {existing_qty} in cart."
        )
        return redirect('cart_detail')
        
    cart.add(medicine=medicine, quantity=qty, override_quantity=override)
    if override:
        messages.success(request, f'Updated "{medicine.name}" quantity to {qty}.')
    else:
        messages.success(request, f'Added {qty} units of "{medicine.name}" to your cart.')
    return redirect('cart_detail')

@customer_required
def cart_remove(request, medicine_id):
    cart = Cart(request)
    medicine = get_object_or_404(Medicine, id=medicine_id)
    cart.remove(medicine)
    messages.info(request, f'Removed "{medicine.name}" from your cart.')
    return redirect('cart_detail')

@customer_required
def cart_detail(request):
    cart = Cart(request)
    # Check current stocks in case stock decreased since items were added
    for item in cart:
        item['stock_exceeded'] = item['medicine'].total_stock < item['quantity']
    return render(request, 'shop/cart.html', {'cart': cart})


# ─── Checkout & Orders Views ──────────────────────────────────────────────────

@customer_required
def checkout(request):

    cart = Cart(request)
    if len(cart) == 0:
        messages.warning(request, "Your cart is empty.")
        return redirect('shop_home')

    if request.method == 'POST':
        shipping_address = request.user.profile.address
        phone = request.user.profile.phone

        if not shipping_address:
            messages.error(request, "Your profile is missing a shipping address. Please update your profile.")
            return redirect('cart_detail')

        # Atomic transaction to ensure DB consistency
        try:
            with transaction.atomic():
                # Step 1: Validate stock for all items using FEFO before making changes
                for item in cart:
                    medicine = item['medicine']
                    req_qty = item['quantity']
                    
                    # Fetch active, unexpired stocks containing quantity
                    active_stocks = Stock.objects.filter(
                        medicine=medicine, 
                        expiry_date__gte=date.today(), 
                        quantity__gt=0
                    ).order_by('expiry_date')

                    total_available = sum(stock.quantity for stock in active_stocks)
                    if total_available < req_qty:
                        raise ValueError(f"Insufficient stock for {medicine.name}. Available: {total_available}, Requested: {req_qty}")

                # Step 2: Create Order
                order = Order.objects.create(
                    customer=request.user,
                    total_amount=cart.get_total_price(),
                    shipping_address=shipping_address,
                    phone=phone,
                    status='pending'
                )

                # Step 3: Deduct stock using FEFO and create OrderItems
                for item in cart:
                    medicine = item['medicine']
                    req_qty = item['quantity']
                    price = item['price']

                    # Deduct from earliest expiring batches first
                    active_stocks = Stock.objects.filter(
                        medicine=medicine, 
                        expiry_date__gte=date.today(), 
                        quantity__gt=0
                    ).order_by('expiry_date')

                    remaining_qty = req_qty
                    for stock in active_stocks:
                        if remaining_qty <= 0:
                            break
                        if stock.quantity > remaining_qty:
                            stock.quantity -= remaining_qty
                            stock.save()
                            remaining_qty = 0
                        elif stock.quantity == remaining_qty:
                            remaining_qty = 0
                            stock.delete()
                        else:
                            remaining_qty -= stock.quantity
                            stock.delete()

                    # Create OrderItem
                    OrderItem.objects.create(
                        order=order,
                        medicine=medicine,
                        quantity=req_qty,
                        price=price
                    )

                # Clear cart on success
                cart.clear()
                messages.success(request, f"Order #{order.id} has been placed successfully! Our dealer will ship it shortly.")
                return redirect('order_detail', order_id=order.id)

        except ValueError as e:
            messages.error(request, str(e))
            return redirect('cart_detail')
        except Exception as e:
            messages.error(request, f"An error occurred while placing your order: {str(e)}")
            return redirect('cart_detail')

    return render(request, 'shop/checkout.html', {'cart': cart})


@customer_required
def my_orders(request):
    orders = Order.objects.filter(customer=request.user).order_by('-created_at')
    return render(request, 'shop/my_orders.html', {'orders': orders})


@customer_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, customer=request.user)
    return render(request, 'shop/order_detail.html', {'order': order})


@customer_required
def shop_dashboard(request):
    # Retrieve customer orders
    orders = Order.objects.filter(customer=request.user).order_by('-created_at')
    
    # Calculate stats
    total_orders = orders.count()
    completed_orders = orders.filter(status='completed').count()
    pending_orders = orders.filter(status='pending').count()
    
    # Sum of all non-cancelled orders total amount
    total_spent = orders.exclude(status='cancelled').aggregate(total=Sum('total_amount'))['total'] or 0.00
    
    # Active cart status
    cart = Cart(request)
    cart_items_count = len(cart)
    cart_total = cart.get_total_price()
    
    # Recent 5 orders for dashboard preview
    recent_orders = orders[:5]
    
    context = {
        'total_orders': total_orders,
        'completed_orders': completed_orders,
        'pending_orders': pending_orders,
        'total_spent': total_spent,
        'cart_items_count': cart_items_count,
        'cart_total': cart_total,
        'recent_orders': recent_orders,
        'profile': request.user.profile,
    }
    return render(request, 'shop/dashboard.html', context)


@customer_required
def shop_profile(request):
    profile = request.user.profile
    return render(request, 'shop/profile.html', {
        'profile': profile
    })

