from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=200)
    price = models.PositiveIntegerField()

    def __str__(self) -> str:
        return self.name


class Purchase(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    person = models.CharField(max_length=200)
    address = models.CharField(max_length=200)
    date = models.DateTimeField(auto_now_add=True)


class Cart(models.Model):
    """Корзина покупателя, привязанная к сессии браузера.

    Вариант 5: покупатель может положить товары в корзину, при этом
    пользователю показывается их общее количество. Корзина может
    содержать несколько экземпляров одного и того же товара.
    """

    session_key = models.CharField(max_length=40, unique=True)
    created = models.DateTimeField(auto_now_add=True)

    def total_quantity(self) -> int:
        """Общее количество единиц товара в корзине."""
        return sum(item.quantity for item in self.items.all())

    def total_price(self) -> int:
        """Общая стоимость корзины."""
        return sum(item.total_price() for item in self.items.all())

    def __str__(self) -> str:
        return f'Корзина {self.session_key[:8]}'


class CartItem(models.Model):
    """Позиция корзины: один товар и его количество (>= 1)."""

    cart = models.ForeignKey(Cart, on_delete=models.CASCADE,
                             related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['cart', 'product'],
                                    name='unique_cart_product'),
        ]

    def total_price(self) -> int:
        return self.product.price * self.quantity

    def __str__(self) -> str:
        return f'{self.product.name} x {self.quantity}'
