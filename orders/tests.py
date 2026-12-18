from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from menu.models import Food, Restaurant

from .models import Order


class OrderFlowTests(TestCase):
    def setUp(self):
        rest = Restaurant.objects.create(name="Test Kitchen", address="Main St")
        self.food = Food.objects.create(restaurant=rest, name="Burger", price=Decimal("100.00"))
        self.user = User.objects.create_user("tester", password="pass12345")

    def _order(self):
        self.client.login(username="tester", password="pass12345")
        self.client.post(reverse("cart:add", args=[self.food.id]), {"quantity": 2})
        return self.client.post(reverse("orders:checkout"),
                                {"full_name": "Test User", "phone": "9999999999", "address": "Some street"})

    def test_place_order(self):
        resp = self._order()
        order = Order.objects.get()
        self.assertRedirects(resp, reverse("orders:detail", args=[order.pk]))
        self.assertEqual(order.total, Decimal("200.00"))
        self.assertEqual(order.items.count(), 1)

    def test_checkout_requires_login(self):
        resp = self.client.get(reverse("orders:checkout"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn("login", resp.url)

    def test_cancel_only_when_placed(self):
        self._order()
        order = Order.objects.get()
        self.client.post(reverse("orders:cancel", args=[order.pk]))
        order.refresh_from_db()
        self.assertEqual(order.status, Order.CANCELLED)

    def test_cannot_view_other_users_order(self):
        self._order()
        order = Order.objects.get()
        User.objects.create_user("other", password="pass12345")
        self.client.login(username="other", password="pass12345")
        self.assertEqual(self.client.get(reverse("orders:detail", args=[order.pk])).status_code, 404)

    def test_menu_search_and_register(self):
        self.assertContains(self.client.get(reverse("menu:food_list"), {"q": "burg"}), "Burger")
        resp = self.client.post(reverse("accounts:register"), {
            "username": "newuser", "email": "n@example.com",
            "password1": "Str0ng-pass-99", "password2": "Str0ng-pass-99"})
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(User.objects.filter(username="newuser").exists())
