
from seller.models import Wishlist, Review
from django.contrib import admin
from .models import CartItem, Address, Order, OrderItem

class CartItemAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'quantity')

class AddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'address', 'city', 'state', 'postal_code', 'country', 'phone')

class OrderAdmin(admin.ModelAdmin):
    list_display = ('user', 'address', 'date_ordered', 'complete', 'transaction_id')

class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('product', 'order', 'quantity', 'date_added')

class WishlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'product')
    search_fields = ('user__username', 'product__name')

class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'rating', 'date')
    search_fields = ('user__username', 'product__name')

admin.site.register(CartItem, CartItemAdmin)
admin.site.register(Address, AddressAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(OrderItem, OrderItemAdmin)
admin.site.register(Review, ReviewAdmin)
admin.site.register(Wishlist, WishlistAdmin)
