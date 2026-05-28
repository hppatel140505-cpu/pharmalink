from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from .forms import DealerSignupForm, ShopSignupForm
from .models import Profile
from django.contrib.auth.forms import AuthenticationForm

def dealer_signup(request):
    if request.method == 'POST':
        form = DealerSignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            
            # Create Profile for Dealer
            Profile.objects.create(
                user=user, 
                role='dealer',
                is_approved=False,
                phone=form.cleaned_data.get('phone'),
                address=form.cleaned_data.get('address')
            )
            
            messages.success(request, "Registration successful! Your account is pending admin approval. You will be able to login once approved.")
            return redirect('dealer_login')
    else:
        form = DealerSignupForm()
    return render(request, 'accounts/dealer_signup.html', {'form': form})

def dealer_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                # Check if the user is a dealer and approved
                try:
                    if user.profile.role == 'dealer':
                        if user.profile.is_approved:
                            login(request, user)
                            messages.success(request, f"Welcome back, {username}!")
                            return redirect('dealer_dashboard')
                        else:
                            messages.warning(request, "Your account is still pending approval. Please wait for admin confirmation.")
                    else:
                        messages.error(request, "Access denied. Only dealer accounts can login here.")
                except Profile.DoesNotExist:
                    messages.error(request, "Profile not found for this user.")
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/dealer_login.html', {'form': form})

def dealer_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('dealer_login')


# ─── Shop / Customer Views ───────────────────────────────────────────────────

def shop_signup(request):
    """
    Registers a new customer account.
    - Creates the Django User and a linked Profile with role='customer'.
    - Customers are auto-approved (no admin approval needed).
    """
    # Already logged-in users should go straight to the shop
    if request.user.is_authenticated:
        return redirect('shop_home')

    if request.method == 'POST':
        form = ShopSignupForm(request.POST)
        if form.is_valid():
            # Save user but don't commit yet so we can set the password
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            # Create an auto-approved customer profile
            Profile.objects.create(
                user=user,
                role='customer',
                is_approved=True,  # customers don't need manual approval
                phone=form.cleaned_data.get('phone', ''),
                shop_name=form.cleaned_data.get('shop_name', ''),
                address=form.cleaned_data.get('address', ''),
            )

            messages.success(request, f"Welcome to PharmaLink, {user.first_name or user.username}! Your account has been created.")
            return redirect('shop_login')
    else:
        form = ShopSignupForm()

    return render(request, 'accounts/shop_signup.html', {'form': form})


def shop_login(request):
    """
    Authenticates a customer and logs them in.
    - Only 'customer' role profiles may use this portal.
    """
    if request.user.is_authenticated:
        return redirect('shop_home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)

            if user is not None:
                try:
                    profile = user.profile
                    if profile.role == 'customer':
                        login(request, user)
                        messages.success(request, f"Welcome back, {user.first_name or username}!")
                        # Redirect to 'next' param if present, else home
                        next_url = request.GET.get('next', 'shop_home')
                        return redirect(next_url)
                    else:
                        messages.error(request, "This portal is for customers only. Dealers please use the dealer login.")
                except Profile.DoesNotExist:
                    messages.error(request, "No profile found for this account. Please register first.")
            else:
                messages.error(request, "Invalid username or password. Please try again.")
        else:
            messages.error(request, "Invalid credentials. Please check and try again.")
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/shop_login.html', {'form': form})


def shop_logout(request):
    """Logs out the current customer and redirects to the shop home."""
    logout(request)
    messages.info(request, "You have been logged out. See you again!")
    return redirect('shop_home')
