from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic.edit import CreateView

from .models import Cart, CartItem, Product, Purchase


def get_cart(request) -> Cart:
    """Возвращает (создавая при необходимости) корзину текущей сессии."""
    if not request.session.session_key:
        request.session.create()
    cart, _ = Cart.objects.get_or_create(
        session_key=request.session.session_key)
    return cart


def index(request):
    products = Product.objects.all()
    cart = get_cart(request)
    context = {
        'products': products,
        'cart_quantity': cart.total_quantity(),
    }
    return render(request, 'shop/index.html', context)


class PurchaseCreate(CreateView):
    model = Purchase
    fields = ['product', 'person', 'address']

    def form_valid(self, form):
        self.object = form.save()
        return HttpResponse(f'Спасибо за покупку, {self.object.person}!')


def add_to_cart(request, product_id):
    """Добавляет один экземпляр товара в корзину.

    Если товар уже есть в корзине, его количество увеличивается
    (вариант 5: в корзине может быть несколько экземпляров товара).
    """
    cart = get_cart(request)
    product = get_object_or_404(Product, pk=product_id)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        item.quantity += 1
        item.save()
    return redirect('cart')


def remove_from_cart(request, item_id):
    """Удаляет позицию корзины."""
    cart = get_cart(request)
    CartItem.objects.filter(cart=cart, pk=item_id).delete()
    return redirect('cart')


def cart_detail(request):
    cart = get_cart(request)
    context = {
        'cart': cart,
        'items': cart.items.select_related('product'),
        'total_quantity': cart.total_quantity(),
        'total_price': cart.total_price(),
    }
    return render(request, 'shop/cart.html', context)
