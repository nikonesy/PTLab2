from datetime import datetime

from django.db import IntegrityError, transaction
from django.test import TestCase

from shop.models import Cart, CartItem, Product, Purchase


class ProductTestCase(TestCase):
    def setUp(self):
        Product.objects.create(name="book", price="740")
        Product.objects.create(name="pencil", price="50")

    def test_correctness_types(self):
        self.assertIsInstance(Product.objects.get(name="book").name, str)
        self.assertIsInstance(Product.objects.get(name="book").price, int)
        self.assertIsInstance(Product.objects.get(name="pencil").name, str)
        self.assertIsInstance(Product.objects.get(name="pencil").price, int)

    def test_correctness_data(self):
        self.assertTrue(Product.objects.get(name="book").price == 740)
        self.assertTrue(Product.objects.get(name="pencil").price == 50)


class PurchaseTestCase(TestCase):
    def setUp(self):
        self.product_book = Product.objects.create(name="book", price="740")
        self.datetime = datetime.now()
        Purchase.objects.create(product=self.product_book,
                                person="Ivanov",
                                address="Svetlaya St.")

    def test_correctness_types(self):
        self.assertIsInstance(Purchase.objects.get(
            product=self.product_book).person, str)
        self.assertIsInstance(Purchase.objects.get(
            product=self.product_book).address, str)
        self.assertIsInstance(Purchase.objects.get(
            product=self.product_book).date, datetime)

    def test_correctness_data(self):
        self.assertTrue(Purchase.objects.get(
            product=self.product_book).person == "Ivanov")
        self.assertTrue(Purchase.objects.get(
            product=self.product_book).address == "Svetlaya St.")
        self.assertTrue(Purchase.objects.get(
            product=self.product_book).date.replace(microsecond=0) ==
            self.datetime.replace(microsecond=0))


class CartTestCase(TestCase):
    """Тесты моделей корзины (вариант 5)."""

    def setUp(self):
        self.cart = Cart.objects.create(session_key="test-session-key")
        self.wine = Product.objects.create(name="Вино", price=890)
        self.beer = Product.objects.create(name="Пиво", price=120)

    def test_empty_cart(self):
        self.assertEqual(self.cart.total_quantity(), 0)
        self.assertEqual(self.cart.total_price(), 0)

    def test_cart_item_price(self):
        item = CartItem.objects.create(cart=self.cart, product=self.wine,
                                       quantity=3)
        self.assertEqual(item.total_price(), 2670)

    def test_total_quantity_and_price(self):
        CartItem.objects.create(cart=self.cart, product=self.wine, quantity=2)
        CartItem.objects.create(cart=self.cart, product=self.beer, quantity=5)
        self.assertEqual(self.cart.total_quantity(), 7)
        self.assertEqual(self.cart.total_price(), 2 * 890 + 5 * 120)

    def test_multiple_instances_of_same_product(self):
        CartItem.objects.create(cart=self.cart, product=self.wine, quantity=4)
        item = self.cart.items.get(product=self.wine)
        self.assertEqual(item.quantity, 4)
        self.assertEqual(self.cart.total_quantity(), 4)

    def test_unique_product_in_cart(self):
        CartItem.objects.create(cart=self.cart, product=self.wine, quantity=1)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                CartItem.objects.create(cart=self.cart, product=self.wine,
                                        quantity=1)
