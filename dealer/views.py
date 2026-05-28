from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from datetime import date, timedelta
from inventory.models import Medicine, Stock
from orders.models import Order, OrderItem
from django.contrib.auth.decorators import login_required
from functools import wraps

def dealer_required(view_func):
    """
    Decorator for views that checks if the user is logged in and
    has a profile with the 'dealer' role.
    """
    @wraps(view_func)
    @login_required(login_url='dealer_login')
    def _wrapped_view(request, *args, **kwargs):
        try:
            if request.user.profile.role == 'dealer':
                return view_func(request, *args, **kwargs)
            messages.error(request, "Access denied. Only authorized dealers can access this dashboard.")
            return redirect('dealer_login')
        except AttributeError:
            messages.error(request, "Access denied. No active dealer profile found.")
            return redirect('dealer_login')
    return _wrapped_view


def portal_entry(request):
    return render(request, 'dealer/portal_entry.html')

@dealer_required
def dealer_dashboard(request):
    from django.db.models import Sum
    from datetime import timedelta
    from django.utils import timezone
    
    # Total Orders
    total_orders = Order.objects.count()
    
    # Monthly Revenue (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    monthly_revenue = Order.objects.filter(
        status='completed', 
        updated_at__gte=thirty_days_ago
    ).aggregate(total=Sum('total_amount'))['total'] or 0.00
    
    # Active Medicines
    active_medicines = Medicine.objects.count()
    
    # Low Stock Alerts (threshold: less than 20)
    low_stock_threshold = 20
    low_stock_items = Stock.objects.filter(quantity__lt=low_stock_threshold, quantity__gt=0).order_by('quantity')[:4]
    low_stock_count = Stock.objects.filter(quantity__lt=low_stock_threshold).count()
    
    # Recent Orders
    recent_orders = Order.objects.select_related('customer').order_by('-created_at')[:5]
    
    context = {
        'total_orders': total_orders,
        'monthly_revenue': monthly_revenue,
        'active_medicines': active_medicines,
        'low_stock_count': low_stock_count,
        'recent_orders': recent_orders,
        'low_stock_items': low_stock_items,
    }
    return render(request, 'dealer/dashboard.html', context)

@dealer_required
def add_medicine(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        category = request.POST.get('category')
        manufacturer = request.POST.get('manufacturer')
        price = request.POST.get('price')
        description = request.POST.get('description')
        image = request.FILES.get('image')

        # Create and save the medicine object
        medicine = Medicine(
            name=name,
            category=category,
            manufacturer=manufacturer,
            price=price,
            description=description,
            image=image
        )
        medicine.save()
        
        messages.success(request, f'Medicine "{name}" added successfully!')
        return redirect('manage_medicines')

    return render(request, 'dealer/add_medicines.html')

@dealer_required
def manage_medicines(request):
    medicines = Medicine.objects.all().order_by('-created_at')
    return render(request, 'dealer/manage_medicines.html', {'medicines': medicines})

@dealer_required
def add_stock(request):
    medicines = Medicine.objects.all().order_by('name')
    if request.method == 'POST':
        medicine_id = request.POST.get('medicine')
        quantity = request.POST.get('quantity')
        batch_number = request.POST.get('batch_number')
        expiry_date_str = request.POST.get('expiry_date')
        manufacturing_date_str = request.POST.get('manufacturing_date')

        # Robust Validation
        if not medicine_id or not quantity or not batch_number or not expiry_date_str:
            messages.error(request, "Please fill in all required fields.")
            return render(request, 'dealer/add_stock.html', {'medicines': medicines})

        try:
            medicine = Medicine.objects.get(id=medicine_id)
            qty = int(quantity)
            if qty < 0:
                raise ValueError("Quantity cannot be negative.")
        except (Medicine.DoesNotExist, ValueError) as e:
            messages.error(request, f"Invalid inputs: {str(e)}")
            return render(request, 'dealer/add_stock.html', {'medicines': medicines})

        # Parse Dates
        try:
            from datetime import datetime
            expiry_date = datetime.strptime(expiry_date_str, '%Y-%m-%d').date()
            manufacturing_date = None
            if manufacturing_date_str:
                manufacturing_date = datetime.strptime(manufacturing_date_str, '%Y-%m-%d').date()
                if manufacturing_date > date.today():
                    messages.error(request, "Manufacturing date cannot be in the future.")
                    return render(request, 'dealer/add_stock.html', {'medicines': medicines})
                if manufacturing_date >= expiry_date:
                    messages.error(request, "Manufacturing date must be before expiry date.")
                    return render(request, 'dealer/add_stock.html', {'medicines': medicines})
        except ValueError:
            messages.error(request, "Invalid date format.")
            return render(request, 'dealer/add_stock.html', {'medicines': medicines})

        # Create Stock batch
        stock = Stock(
            medicine=medicine,
            quantity=qty,
            batch_number=batch_number,
            expiry_date=expiry_date,
            manufacturing_date=manufacturing_date
        )
        stock.save()

        messages.success(request, f'Stock for "{medicine.name}" (Batch: {batch_number}) added successfully!')
        return redirect('manage_stock')

    return render(request, 'dealer/add_stock.html', {'medicines': medicines})

@dealer_required
def manage_stock(request):
    stocks = Stock.objects.all().order_by('expiry_date')
    
    # Search
    search_query = request.GET.get('search', '').strip()
    if search_query:
        stocks = stocks.filter(
            Q(medicine__name__icontains=search_query) | 
            Q(batch_number__icontains=search_query)
        )
        
    # Status Filtering
    status_filter = request.GET.get('status', '').strip()
    today = date.today()
    
    if status_filter == 'expired':
        stocks = stocks.filter(expiry_date__lt=today)
    elif status_filter == 'expiring_soon':
        stocks = stocks.filter(expiry_date__gte=today, expiry_date__lte=today + timedelta(days=90))
    elif status_filter == 'low_stock':
        stocks = stocks.filter(quantity__lte=10, expiry_date__gte=today)
    elif status_filter == 'active':
        stocks = stocks.filter(quantity__gt=10, expiry_date__gt=today + timedelta(days=90))
        
    return render(request, 'dealer/manage_stock.html', {
        'stocks': stocks,
        'search_query': search_query,
        'status_filter': status_filter,
    })

@dealer_required
def edit_stock(request, stock_id):
    stock = get_object_or_404(Stock, id=stock_id)
    medicines = Medicine.objects.all().order_by('name')
    
    if request.method == 'POST':
        medicine_id = request.POST.get('medicine')
        quantity = request.POST.get('quantity')
        batch_number = request.POST.get('batch_number')
        expiry_date_str = request.POST.get('expiry_date')
        manufacturing_date_str = request.POST.get('manufacturing_date')

        # Robust Validation
        if not medicine_id or not quantity or not batch_number or not expiry_date_str:
            messages.error(request, "Please fill in all required fields.")
            return render(request, 'dealer/edit_stock.html', {'stock': stock, 'medicines': medicines})

        try:
            medicine = Medicine.objects.get(id=medicine_id)
            qty = int(quantity)
            if qty < 0:
                raise ValueError("Quantity cannot be negative.")
        except (Medicine.DoesNotExist, ValueError) as e:
            messages.error(request, f"Invalid inputs: {str(e)}")
            return render(request, 'dealer/edit_stock.html', {'stock': stock, 'medicines': medicines})

        # Parse Dates
        try:
            from datetime import datetime
            expiry_date = datetime.strptime(expiry_date_str, '%Y-%m-%d').date()
            manufacturing_date = None
            if manufacturing_date_str:
                manufacturing_date = datetime.strptime(manufacturing_date_str, '%Y-%m-%d').date()
                if manufacturing_date > date.today():
                    messages.error(request, "Manufacturing date cannot be in the future.")
                    return render(request, 'dealer/edit_stock.html', {'stock': stock, 'medicines': medicines})
                if manufacturing_date >= expiry_date:
                    messages.error(request, "Manufacturing date must be before expiry date.")
                    return render(request, 'dealer/edit_stock.html', {'stock': stock, 'medicines': medicines})
        except ValueError:
            messages.error(request, "Invalid date format.")
            return render(request, 'dealer/edit_stock.html', {'stock': stock, 'medicines': medicines})

        # Update Stock batch
        stock.medicine = medicine
        stock.quantity = qty
        if qty == 0:
            stock.delete()
            messages.success(request, f'Stock batch (ID: {stock.id}) was set to 0 and has been automatically removed!')
        else:
            stock.batch_number = batch_number
            stock.expiry_date = expiry_date
            stock.manufacturing_date = manufacturing_date
            stock.save()
            messages.success(request, f'Stock batch (ID: {stock.id}) updated successfully!')
        return redirect('manage_stock')

    # Format dates for input field value="YYYY-MM-DD"
    formatted_expiry = stock.expiry_date.strftime('%Y-%m-%d') if stock.expiry_date else ''
    formatted_mfg = stock.manufacturing_date.strftime('%Y-%m-%d') if stock.manufacturing_date else ''

    return render(request, 'dealer/edit_stock.html', {
        'stock': stock,
        'medicines': medicines,
        'formatted_expiry': formatted_expiry,
        'formatted_mfg': formatted_mfg,
    })

@dealer_required
def delete_stock(request, stock_id):
    stock = get_object_or_404(Stock, id=stock_id)
    if request.method == 'POST':
        batch_num = stock.batch_number
        med_name = stock.medicine.name
        stock.delete()
        messages.success(request, f'Stock batch "{batch_num}" for "{med_name}" has been deleted successfully.')
    return redirect('manage_stock')

@dealer_required
def manage_orders(request):
    status_filter = request.GET.get('status', '').strip()
    orders = Order.objects.all().order_by('-created_at')
    
    if status_filter in ['pending', 'completed', 'cancelled']:
        orders = orders.filter(status=status_filter)
        
    return render(request, 'dealer/manage_orders.html', {
        'orders': orders,
        'status_filter': status_filter
    })

@dealer_required
def dealer_order_detail(request, order_id):
    from django.contrib.auth.models import User
    order = get_object_or_404(Order, id=order_id)
    delivery_persons = User.objects.filter(profile__role='delivery')
    return render(request, 'dealer/dealer_order_detail.html', {'order': order, 'delivery_persons': delivery_persons})

@dealer_required
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'prepare':
            order.status = 'prepared'
            order.save()
            messages.success(request, f"Order #{order.id} marked as Prepared.")
        elif action == 'complete':
            order.status = 'completed'
            order.save()
            messages.success(request, f"Order #{order.id} marked as Completed.")
        elif action == 'cancel':
            # Restore stock logic
            from django.db import transaction
            try:
                with transaction.atomic():
                    for item in order.items.all():
                        medicine = item.medicine
                        if medicine:
                            # Try to find the earliest unexpired batch of this medicine
                            earliest_batch = Stock.objects.filter(
                                medicine=medicine, 
                                expiry_date__gte=date.today()
                            ).order_by('expiry_date').first()
                            
                            if earliest_batch:
                                earliest_batch.quantity += item.quantity
                                earliest_batch.save()
                            else:
                                # Create a restored stock batch with 1 year expiration
                                Stock.objects.create(
                                    medicine=medicine,
                                    quantity=item.quantity,
                                    batch_number=f"RST-{order.id}",
                                    expiry_date=date.today() + timedelta(days=365)
                                )
                    order.status = 'cancelled'
                    order.save()
                    messages.warning(request, f"Order #{order.id} has been Cancelled and stock has been restored to inventory.")
            except Exception as e:
                messages.error(request, f"Failed to cancel order: {str(e)}")
                
    return redirect('dealer_order_detail', order_id=order.id)

@dealer_required
def assign_delivery_person(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        from django.contrib.auth.models import User
        delivery_person_id = request.POST.get('delivery_person')
        if delivery_person_id:
            try:
                person = User.objects.get(id=delivery_person_id, profile__role='delivery')
                order.delivery_person = person
                order.save()
                messages.success(request, f"Order #{order.id} assigned to {person.username} for delivery.")
            except User.DoesNotExist:
                messages.error(request, "Invalid delivery person selected.")
        else:
            messages.error(request, "Please select a delivery person.")
    return redirect('dealer_order_detail', order_id=order.id)

@dealer_required
def print_invoice(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'dealer/invoice.html', {'order': order})

@dealer_required
def manage_customers(request):
    # Fetch all customers (medical shops)
    from accounts.models import Profile
    customers = Profile.objects.filter(role='customer').select_related('user').order_by('-user__date_joined')
    
    return render(request, 'dealer/manage_customers.html', {
        'customers': customers
    })
@dealer_required
def dealer_reports(request):
    from django.db.models import Sum, Count, F
    
    # Overview Metrics
    total_orders = Order.objects.count()
    completed_orders = Order.objects.filter(status='completed').count()
    pending_orders = Order.objects.filter(status='pending').count()
    
    total_revenue = Order.objects.filter(status='completed').aggregate(total=Sum('total_amount'))['total'] or 0.00
    total_pending_revenue = Order.objects.filter(status='pending').aggregate(total=Sum('total_amount'))['total'] or 0.00
    
    # Recent Sales
    recent_sales = Order.objects.filter(status='completed').order_by('-updated_at')[:10]
    
    # Top Selling Medicines
    # We aggregate quantity sold for each medicine from completed orders
    top_medicines = OrderItem.objects.filter(order__status='completed') \
        .values('medicine__name', 'medicine__id') \
        .annotate(total_sold=Sum('quantity'), revenue=Sum(F('quantity') * F('price'))) \
        .order_by('-total_sold')[:5]

    return render(request, 'dealer/reports.html', {
        'total_orders': total_orders,
        'completed_orders': completed_orders,
        'pending_orders': pending_orders,
        'total_revenue': total_revenue,
        'total_pending_revenue': total_pending_revenue,
        'recent_sales': recent_sales,
        'top_medicines': top_medicines,
    })

@dealer_required
def dealer_profile(request):
    profile = request.user.profile
    return render(request, 'dealer/profile.html', {
        'profile': profile
    })
