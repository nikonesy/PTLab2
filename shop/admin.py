from django.contrib import admin

from .models import Cart, CartItem, Product, Purchase

admin.site.register(Product)
admin.site.register(Purchase)
admin.site.register(Cart)
admin.site.register(CartItem)
