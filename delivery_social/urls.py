from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('login/', views.login_view, name='login'),
    path('register/customer/', views.register_customer, name='register_customer'),
    path('register/restaurant/', views.register_restaurant, name='register_restaurant'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboards / Core
    path('', views.home_redirect, name='home'),
    path('feed/', views.social_feed, name='social_feed'),
    path('post/create/', views.create_post, name='create_post'),
    path('post/<int:post_id>/like/', views.like_post, name='like_post'),
    path('post/<int:post_id>/comment/', views.comment_post, name='comment_post'),
    path('post/<int:post_id>/delete/', views.delete_post, name='delete_post'),
    
    # Customer dashboard (Removed user-backend reference)
    path('dashboard/customer/', views.user_backend_post, name='user_backend'),
    path('dashboard/customer/order-food/', views.user_backend_order, name='order_food'),
    path('dashboard/customer/profile/', views.user_backend_profile, name='user_profile'),
    path('dashboard/customer/delete-account/', views.delete_account, name='delete_account'),
    path('order/<int:order_id>/cancel/', views.cancel_order, name='cancel_order'),
    
    # Restaurant dashboard (Removed restaurant-backend reference)
    path('dashboard/restaurant/', views.restaurant_backend_menu, name='restaurant_backend'),
    path('dashboard/restaurant/post/', views.restaurant_backend_post, name='restaurant_post'),
    path('dashboard/restaurant/profile/', views.restaurant_backend_profile, name='restaurant_profile'),
    path('dashboard/restaurant/orders/', views.restaurant_backend_orders, name='restaurant_orders'),
    path('dashboard/restaurant/menu/add/', views.add_menu_item, name='add_menu_item'),
    path('dashboard/restaurant/menu/edit/<int:item_id>/', views.edit_menu_item, name='edit_menu_item'),
    path('dashboard/restaurant/menu/delete/<int:item_id>/', views.delete_menu_item, name='delete_menu_item'),
    path('order/<int:order_id>/decline/', views.decline_order, name='decline_order'),
    path('order/<int:order_id>/prepare/', views.prepare_order, name='prepare_order'),
    path('order/<int:order_id>/out_for_delivery/', views.out_for_delivery_order, name='out_for_delivery_order'),
    path('order/<int:order_id>/deliver/', views.deliver_order, name='deliver_order'),

    # Superuser Custom Admin Dashboard
    path('admin/', views.custom_admin_dashboard, name='custom_admin'),
    path('admin/user/delete/<int:user_id>/', views.admin_delete_user, name='admin_delete_user'),
    path('admin/user/change-password/<int:user_id>/', views.admin_change_password, name='admin_change_password'),

    # Auto-reloader API
    path('api/server-info/', views.server_info, name='server_info'),
]
