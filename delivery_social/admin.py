from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, CustomerProfile, RestaurantProfile, FoodItem, Order, OrderItem, Post, Comment

class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ['username', 'email', 'phone_number', 'is_customer', 'is_restaurant', 'is_staff']
    fieldsets = UserAdmin.fieldsets + (
        ('Custom Role & Contact fields', {'fields': ('is_customer', 'is_restaurant', 'phone_number')}),
    )

class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'pin_code']
    search_fields = ['name', 'user__username', 'pin_code']

class RestaurantProfileAdmin(admin.ModelAdmin):
    list_display = ['restaurant_name', 'user', 'pin_code']
    search_fields = ['restaurant_name', 'user__username', 'pin_code']

class FoodItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'preparation_time', 'rating']
    list_filter = ['category']
    search_fields = ['name', 'category']

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'restaurant', 'status', 'total_amount', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['customer__name', 'restaurant__restaurant_name']
    inlines = [OrderItemInline]

class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0

class PostAdmin(admin.ModelAdmin):
    list_display = ['id', 'author', 'created_at', 'likes_count']
    search_fields = ['content', 'author__username']
    inlines = [CommentInline]

    def likes_count(self, obj):
        return obj.likes.count()
    likes_count.short_description = 'Likes'

admin.site.register(User, CustomUserAdmin)
admin.site.register(CustomerProfile, CustomerProfileAdmin)
admin.site.register(RestaurantProfile, RestaurantProfileAdmin)
admin.site.register(FoodItem, FoodItemAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(Post, PostAdmin)
admin.site.register(Comment)
