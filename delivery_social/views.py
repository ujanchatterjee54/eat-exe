import json
import time
from django.shortcuts import render, redirect, get_object_or_404
SERVER_START_TIME = time.time()
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg, Count
from django.http import JsonResponse, HttpResponseForbidden
from django.contrib.auth.forms import PasswordChangeForm
from django.views.decorators.http import require_POST

from .models import User, CustomerProfile, RestaurantProfile, FoodItem, Order, OrderItem, Post, Comment
from .forms import (
    CustomerRegistrationForm,
    RestaurantRegistrationForm,
    CustomerProfileForm,
    RestaurantProfileForm,
    FoodItemForm,
    PostForm
)

def home_redirect(request):
    """Redirect logged-in users to their correct dashboard, or to login."""
    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect('custom_admin')
        elif request.user.is_restaurant:
            return redirect('restaurant_backend')
        elif request.user.is_customer:
            return redirect('user_backend')
    return redirect('login')

def login_view(request):
    """Handle customer and restaurant login with role validation."""
    if request.user.is_authenticated:
        return home_redirect(request)
        
    role = 'customer'  # default
    if request.method == 'POST':
        role = request.POST.get('role', 'customer')
        identifier = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=identifier, password=password)
        if user is not None:
            if user.is_superuser:
                login(request, user)
                messages.success(request, f"Welcome back, Administrator {user}!")
                return redirect('custom_admin')
            elif role == 'restaurant' and not user.is_restaurant:
                messages.error(request, "This account is not registered as a Restaurant.")
            elif role == 'customer' and not user.is_customer:
                messages.error(request, "This account is not registered as a Customer.")
            else:
                login(request, user)
                messages.success(request, f"Welcome back, {user}!")
                return home_redirect(request)
        else:
            messages.error(request, "Invalid username, email, phone number, or password.")
            
    return render(request, 'delivery_social/login.html', {'role': role})

def register_customer(request):
    """Handle customer registration, profile creation, and auto-login."""
    if request.user.is_authenticated:
        return home_redirect(request)
        
    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            # Create user
            user = form.save(commit=False)
            user.is_customer = True
            user.email = form.cleaned_data.get('email')
            user.phone_number = form.cleaned_data.get('phone_number')
            user.set_password(form.cleaned_data.get('password'))
            user.save()
            
            # Create profile
            CustomerProfile.objects.create(
                user=user,
                name=form.cleaned_data.get('name'),
                address=form.cleaned_data.get('address'),
                pin_code=form.cleaned_data.get('pin_code')
            )
            
            login(request, user, backend='delivery_social.auth_backends.EmailOrPhoneOrUsernameBackend')
            messages.success(request, "Registration successful! Welcome to Eat.exe.")
            return redirect('user_backend')
    else:
        form = CustomerRegistrationForm()
        
    return render(request, 'delivery_social/register_customer.html', {'form': form})

def register_restaurant(request):
    """Handle restaurant registration, profile creation, menu parsing, and auto-login."""
    if request.user.is_authenticated:
        return home_redirect(request)
        
    if request.method == 'POST':
        form = RestaurantRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_restaurant = True
            user.email = form.cleaned_data.get('email')
            user.phone_number = form.cleaned_data.get('phone_number')
            user.set_password(form.cleaned_data.get('password'))
            user.save()
            
            # Create profile
            menu_json = form.cleaned_data.get('menu_json', '[]')
            restaurant_profile = RestaurantProfile.objects.create(
                user=user,
                restaurant_name=form.cleaned_data.get('restaurant_name'),
                address=form.cleaned_data.get('address'),
                pin_code=form.cleaned_data.get('pin_code'),
                menu_json=menu_json
            )
            
            # Parse menu JSON and add items
            try:
                items = json.loads(menu_json)
                for item in items:
                    name = item.get('name')
                    category = item.get('category')
                    price = item.get('price')
                    prep_time = item.get('prep_time', 20)
                    rating = item.get('rating', 4.0)
                    
                    # Create food item or link existing
                    food_item = FoodItem.objects.create(
                        name=name,
                        category=category,
                        price=price,
                        preparation_time=prep_time,
                        rating=rating
                    )
                    food_item.restaurants.add(restaurant_profile)
            except Exception as e:
                # Fallback if parsing fails despite clean checks
                pass
                
            login(request, user, backend='delivery_social.auth_backends.EmailOrPhoneOrUsernameBackend')
            messages.success(request, "Restaurant registration successful!")
            return redirect('restaurant_backend')
    else:
        form = RestaurantRegistrationForm()
        
    return render(request, 'delivery_social/register_restaurant.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('login')


# ==============================================================================
# SOCIAL FEED VIEWS
# ==============================================================================

@login_required
def social_feed(request):
    """Display the feed with posts, creation form, likes, and comments."""
    posts = Post.objects.all().prefetch_related('comments__author', 'likes')
    post_form = PostForm()
    return render(request, 'delivery_social/social_feed.html', {
        'posts': posts,
        'post_form': post_form,
        'active_page': 'feed'
    })

@login_required
@require_POST
def create_post(request):
    """Handle creation of a new post with optional image upload."""
    form = PostForm(request.POST, request.FILES)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        messages.success(request, "Your post was published!")
    else:
        messages.error(request, "Could not publish your post. Check input.")
    
    # Redirect back to where the post was sent from
    next_url = request.POST.get('next', 'social_feed')
    return redirect(next_url)

@login_required
@require_POST
def like_post(request, post_id):
    """Toggle a like on a post. Handles AJAX returns or normal redirect."""
    post = get_object_or_404(Post, id=post_id)
    liked = False
    if request.user in post.likes.all():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
        liked = True
        
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'liked': liked,
            'likes_count': post.likes.count()
        })
    return redirect(request.META.get('HTTP_REFERER', 'social_feed'))

@login_required
@require_POST
def comment_post(request, post_id):
    """Add a comment to a post."""
    post = get_object_or_404(Post, id=post_id)
    content = request.POST.get('content', '').strip()
    if content:
        Comment.objects.create(
            post=post,
            author=request.user,
            content=content
        )
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            # return comment markup or data
            return JsonResponse({
                'success': True,
                'comment': {
                    'author': request.user.username,
                    'author_display': str(request.user),
                    'content': content,
                    'created_at': 'Just now'
                }
            })
        messages.success(request, "Comment added.")
    return redirect(request.META.get('HTTP_REFERER', 'social_feed'))


# ==============================================================================
# CUSTOMER DASHBOARD VIEWS
# ==============================================================================

@login_required
def user_backend_post(request):
    """Default customer landing page - post/feed view specific to user."""
    if not request.user.is_customer:
        return redirect('home')
    
    # Customer can create posts and see the social feed here as the default landing
    posts = Post.objects.all().prefetch_related('comments__author', 'likes')
    post_form = PostForm()
    
    return render(request, 'delivery_social/customer_dashboard_post.html', {
        'posts': posts,
        'post_form': post_form,
        'active_page': 'post_stuff'
    })

@login_required
def user_backend_order(request):
    """Customer 'Order Food' page with filters, search, and ordering."""
    if not request.user.is_customer:
        return redirect('home')
        
    profile = request.user.customer_profile
    food_items = FoodItem.objects.all().prefetch_related('restaurants')
    
    # Filters
    search_query = request.GET.get('search', '').strip()
    category = request.GET.get('category', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    min_rating = request.GET.get('min_rating', '').strip()
    max_speed = request.GET.get('max_speed', '').strip()
    
    if search_query:
        food_items = food_items.filter(Q(name__icontains=search_query) | Q(category__icontains=search_query))
    if category:
        food_items = food_items.filter(category__iexact=category)
    if max_price:
        try:
            food_items = food_items.filter(price__lte=float(max_price))
        except ValueError:
            pass
    if min_rating:
        try:
            food_items = food_items.filter(rating__gte=float(min_rating))
        except ValueError:
            pass
    if max_speed:
        try:
            food_items = food_items.filter(preparation_time__lte=int(max_speed))
        except ValueError:
            pass
            
    # Categories for filters
    categories = FoodItem.objects.values_list('category', flat=True).distinct()
    
    # Process Order placement
    if request.method == 'POST':
        item_id = request.POST.get('item_id')
        restaurant_id = request.POST.get('restaurant_id')
        quantity = int(request.POST.get('quantity', 1))
        
        food_item = get_object_or_404(FoodItem, id=item_id)
        restaurant = get_object_or_404(RestaurantProfile, id=restaurant_id)
        
        # Make sure restaurant actually sells the item
        if restaurant in food_item.restaurants.all():
            total = food_item.price * quantity
            order = Order.objects.create(
                customer=profile,
                restaurant=restaurant,
                total_amount=total,
                status='Pending'
            )
            OrderItem.objects.create(
                order=order,
                food_item=food_item,
                quantity=quantity,
                price=food_item.price
            )
            messages.success(request, f"Order placed successfully! Order #{order.id} is pending restaurant confirmation.")
            return redirect('order_food')
        else:
            messages.error(request, "This restaurant does not offer this item.")
            
    # Order history
    orders = Order.objects.filter(customer=profile).order_by('-created_at').prefetch_related('order_items__food_item', 'restaurant')
    
    return render(request, 'delivery_social/customer_dashboard_order.html', {
        'food_items': food_items,
        'categories': categories,
        'orders': orders,
        'active_page': 'order_food',
        'filters': {
            'search': search_query,
            'category': category,
            'max_price': max_price,
            'min_rating': min_rating,
            'max_speed': max_speed
        }
    })

@login_required
def user_backend_profile(request):
    """Customer Profile management page."""
    if not request.user.is_customer:
        return redirect('home')
        
    profile = request.user.customer_profile
    profile_form = CustomerProfileForm(instance=profile, user=request.user)
    password_form = PasswordChangeForm(request.user)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'update_profile':
            profile_form = CustomerProfileForm(request.POST, instance=profile, user=request.user)
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, "Profile updated successfully.")
                return redirect('user_profile')
        elif action == 'change_password':
            password_form = PasswordChangeForm(request.user, request.POST)
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Password changed successfully.")
                return redirect('user_profile')
            else:
                messages.error(request, "Please correct the password errors below.")
                
    return render(request, 'delivery_social/customer_dashboard_profile.html', {
        'profile_form': profile_form,
        'password_form': password_form,
        'active_page': 'manage_profile'
    })

@login_required
def delete_account(request):
    """Delete a user account."""
    if request.method == 'POST':
        user = request.user
        logout(request)
        user.delete()
        messages.success(request, "Your account has been successfully deleted.")
        return redirect('login')
    return redirect('home')


# ==============================================================================
# RESTAURANT DASHBOARD VIEWS
# ==============================================================================

@login_required
def restaurant_backend_menu(request):
    """Default landing page for restaurants: Menu Management."""
    if not request.user.is_restaurant:
        return redirect('home')
        
    profile = request.user.restaurant_profile
    menu_items = profile.menu_items.all()
    
    # Prepare Add Item Form
    add_form = FoodItemForm()
    
    return render(request, 'delivery_social/restaurant_dashboard_menu.html', {
        'menu_items': menu_items,
        'add_form': add_form,
        'active_page': 'menu_management'
    })

@login_required
def restaurant_backend_post(request):
    """Restaurant post creation page."""
    if not request.user.is_restaurant:
        return redirect('home')
        
    posts = Post.objects.all().prefetch_related('comments__author', 'likes')
    post_form = PostForm()
    
    return render(request, 'delivery_social/restaurant_dashboard_post.html', {
        'posts': posts,
        'post_form': post_form,
        'active_page': 'post_stuff'
    })

@login_required
def restaurant_backend_profile(request):
    """Restaurant profile management page."""
    if not request.user.is_restaurant:
        return redirect('home')
        
    profile = request.user.restaurant_profile
    profile_form = RestaurantProfileForm(instance=profile, user=request.user)
    password_form = PasswordChangeForm(request.user)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'update_profile':
            profile_form = RestaurantProfileForm(request.POST, instance=profile, user=request.user)
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, "Profile updated successfully.")
                return redirect('restaurant_profile')
        elif action == 'change_password':
            password_form = PasswordChangeForm(request.user, request.POST)
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Password changed successfully.")
                return redirect('restaurant_profile')
            else:
                messages.error(request, "Please correct the password errors below.")
                
    return render(request, 'delivery_social/restaurant_dashboard_profile.html', {
        'profile_form': profile_form,
        'password_form': password_form,
        'active_page': 'manage_profile'
    })

@login_required
def restaurant_backend_orders(request):
    """Restaurant backend order history & management."""
    if not request.user.is_restaurant:
        return redirect('home')
        
    profile = request.user.restaurant_profile
    orders = Order.objects.filter(restaurant=profile).order_by('-created_at').prefetch_related('order_items__food_item', 'customer')
    
    return render(request, 'delivery_social/restaurant_dashboard_orders.html', {
        'orders': orders,
        'active_page': 'orders'
    })

@login_required
@require_POST
def update_order_status(request, order_id):
    """Update order status (Pending -> Preparing -> Out for Delivery -> Delivered)."""
    if not request.user.is_restaurant:
        return HttpResponseForbidden()
        
    profile = request.user.restaurant_profile
    order = get_object_or_404(Order, id=order_id, restaurant=profile)
    
    new_status = request.POST.get('status')
    if new_status in dict(Order.STATUS_CHOICES):
        order.status = new_status
        order.save()
        messages.success(request, f"Order #{order.id} status updated to {new_status}.")
        
    return redirect('restaurant_orders')

@login_required
@require_POST
def add_menu_item(request):
    """Add a new food item or link existing to the restaurant."""
    if not request.user.is_restaurant:
        return HttpResponseForbidden()
        
    profile = request.user.restaurant_profile
    form = FoodItemForm(request.POST)
    
    if form.is_valid():
        name = form.cleaned_data.get('name')
        category = form.cleaned_data.get('category')
        price = form.cleaned_data.get('price')
        prep_time = form.cleaned_data.get('preparation_time')
        rating = form.cleaned_data.get('rating')
        
        # Check if identical food item exists (to avoid duplicate items)
        food_item = FoodItem.objects.filter(
            name__iexact=name,
            category__iexact=category,
            price=price,
            preparation_time=prep_time
        ).first()
        
        if food_item:
            food_item.restaurants.add(profile)
        else:
            food_item = form.save()
            food_item.restaurants.add(profile)
            
        messages.success(request, f"Menu item '{name}' added successfully.")
    else:
        messages.error(request, "Failed to add menu item. Verify parameters.")
        
    return redirect('restaurant_backend')

@login_required
def edit_menu_item(request, item_id):
    """Edit menu item. Duplicates item if shared to prevent editing for other restaurants."""
    if not request.user.is_restaurant:
        return redirect('home')
        
    profile = request.user.restaurant_profile
    food_item = get_object_or_404(FoodItem, id=item_id, restaurants=profile)
    
    if request.method == 'POST':
        form = FoodItemForm(request.POST)
        if form.is_valid():
            # If food item is shared by other restaurants, we must copy it
            other_restaurants = food_item.restaurants.exclude(id=profile.id)
            
            if other_restaurants.exists():
                # Remove this restaurant from the old item
                food_item.restaurants.remove(profile)
                # Create a new standalone item for this restaurant
                new_item = form.save()
                new_item.restaurants.add(profile)
            else:
                # Save edits on this item since it is unique to this restaurant
                form = FoodItemForm(request.POST, instance=food_item)
                form.save()
                
            messages.success(request, f"Menu item '{food_item.name}' updated successfully.")
            return redirect('restaurant_backend')
    else:
        form = FoodItemForm(instance=food_item)
        
    return render(request, 'delivery_social/restaurant_edit_menu_item.html', {
        'form': form,
        'item': food_item
    })

@login_required
@require_POST
def delete_menu_item(request, item_id):
    """Remove restaurant association from food item. Deletes item if no restaurants remain."""
    if not request.user.is_restaurant:
        return HttpResponseForbidden()
        
    profile = request.user.restaurant_profile
    food_item = get_object_or_404(FoodItem, id=item_id, restaurants=profile)
    
    # Remove association
    food_item.restaurants.remove(profile)
    
    # If no restaurants remaining, delete the item object
    if not food_item.restaurants.exists():
        food_item.delete()
        
    messages.success(request, f"Menu item '{food_item.name}' removed from your menu.")
    return redirect('restaurant_backend')


@login_required
@require_POST
def cancel_order(request, order_id):
    """Cancel a customer order if it belongs to the logged-in customer."""
    profile = get_object_or_404(CustomerProfile, user=request.user)
    order = get_object_or_404(Order, id=order_id, customer=profile)
    
    if order.status in ['Pending', 'Preparing']:
        order.status = 'Cancelled'
        order.save()
        messages.success(request, f"Order #{order.id} has been cancelled successfully.")
    else:
        messages.error(request, f"Order #{order.id} cannot be cancelled as it is already {order.status.lower()}.")
        
    return redirect('order_food')

@login_required
@require_POST
def decline_order(request, order_id):
    """Decline a customer order (Restaurant action)."""
    if not request.user.is_restaurant:
        return HttpResponseForbidden()
    profile = request.user.restaurant_profile
    order = get_object_or_404(Order, id=order_id, restaurant=profile)
    
    order.status = 'Declined'
    order.save()
    messages.success(request, f"Order #{order.id} has been declined.")
    return redirect('restaurant_orders')

@login_required
@require_POST
def deliver_order(request, order_id):
    """Mark a customer order as delivered (Restaurant action)."""
    if not request.user.is_restaurant:
        return HttpResponseForbidden()
    profile = request.user.restaurant_profile
    order = get_object_or_404(Order, id=order_id, restaurant=profile)
    
    order.status = 'Delivered'
    order.save()
    messages.success(request, f"Order #{order.id} has been marked as Delivered.")
    return redirect('restaurant_orders')

@login_required
def custom_admin_dashboard(request):
    """Custom Administrator Dashboard for Managing Customers & Restaurants (Superuser only)."""
    if not request.user.is_superuser:
        return HttpResponseForbidden("You do not have permission to access the admin dashboard.")
        
    customers = User.objects.filter(is_customer=True).prefetch_related('customer_profile')
    restaurants = User.objects.filter(is_restaurant=True).prefetch_related('restaurant_profile')
    orders = Order.objects.all().order_by('-created_at').prefetch_related('customer', 'restaurant', 'order_items__food_item')
    
    return render(request, 'delivery_social/admin_dashboard.html', {
        'customers': customers,
        'restaurants': restaurants,
        'orders': orders,
        'active_page': 'admin_dashboard'
    })

@login_required
@require_POST
def admin_delete_user(request, user_id):
    """Admin Delete Customer or Restaurant."""
    if not request.user.is_superuser:
        return HttpResponseForbidden()
        
    target_user = get_object_or_404(User, id=user_id)
    name = str(target_user)
    target_user.delete()
    messages.success(request, f"User account '{name}' has been deleted.")
    return redirect('custom_admin')

@login_required
@require_POST
def admin_change_password(request, user_id):
    """Admin Change Password for Customer or Restaurant."""
    if not request.user.is_superuser:
        return HttpResponseForbidden()
        
    target_user = get_object_or_404(User, id=user_id)
    new_password = request.POST.get('new_password', '').strip()
    
    if len(new_password) < 6:
        messages.error(request, "Password must be at least 6 characters long.")
    else:
        target_user.set_password(new_password)
        target_user.save()
        messages.success(request, f"Password for '{target_user}' has been updated.")
        
    return redirect('custom_admin')

def server_info(request):
    """Returns server start time to monitor reloads on code change."""
    return JsonResponse({'start_time': SERVER_START_TIME})
