from django.test import Client, TestCase
from django.urls import reverse

from shop.models import Cart, CartItem, Product
from shop.views import PurchaseCreate


class PurchaseCreateTestCase(TestCase):
    def setUp(self):
        self.client = Client()

    def test_webpage_accessibility(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)


class CartViewsTestCase(TestCase):
    """Тесты представлений корзины (вариант 5)."""

    def setUp(self):
        self.client = Client()
        self.wine = Product.objects.create(name='Вино', price=890)
        self.beer = Product.objects.create(name='Пиво', price=120)

    def test_add_to_cart_creates_item(self):
        response = self.client.get(
            reverse('add_to_cart', args=[self.wine.id]))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(CartItem.objects.count(), 1)
        item = CartItem.objects.get()
        self.assertEqual(item.product, self.wine)
        self.assertEqual(item.quantity, 1)

    def test_add_same_product_twice_increments_quantity(self):
        self.client.get(reverse('add_to_cart', args=[self.wine.id]))
        self.client.get(reverse('add_to_cart', args=[self.wine.id]))
        self.assertEqual(Cart.objects.count(), 1)
        item = CartItem.objects.get()
        self.assertEqual(item.quantity, 2)

    def test_cart_page_shows_total_quantity(self):
        self.client.get(reverse('add_to_cart', args=[self.wine.id]))
        self.client.get(reverse('add_to_cart', args=[self.wine.id]))
        self.client.get(reverse('add_to_cart', args=[self.beer.id]))
        response = self.client.get(reverse('cart'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'total-quantity">3')

    def test_cart_page_shows_total_price(self):
        self.client.get(reverse('add_to_cart', args=[self.wine.id]))
        self.client.get(reverse('add_to_cart', args=[self.beer.id]))
        response = self.client.get(reverse('cart'))
        self.assertContains(response, 'Общая стоимость: <b>1010</b>')

    def test_cart_page_starts_empty(self):
        response = self.client.get(reverse('cart'))
        self.assertContains(response, 'Корзина пуста')

    def test_remove_from_cart(self):
        self.client.get(reverse('add_to_cart', args=[self.wine.id]))
        item = CartItem.objects.get()
        self.client.get(reverse('remove_from_cart', args=[item.id]))
        self.assertEqual(CartItem.objects.count(), 0)

    def test_index_shows_cart_quantity(self):
        self.client.get(reverse('add_to_cart', args=[self.wine.id]))
        response = self.client.get(reverse('index'))
        self.assertContains(response, 'cart-quantity">1')

    def test_different_sessions_have_different_carts(self):
        other_client = Client()
        other_client.get(reverse('add_to_cart', args=[self.wine.id]))
        self.client.get(reverse('add_to_cart', args=[self.beer.id]))
        self.assertEqual(Cart.objects.count(), 2)
