from django.conf import settings
from django.db import models


class Order(models.Model):
    PLACED, PREPARING, OUT_FOR_DELIVERY, DELIVERED, CANCELLED = (
        "placed", "preparing", "out_for_delivery", "delivered", "cancelled")
    STATUS_CHOICES = [
        (PLACED, "Order placed"),
        (PREPARING, "Preparing"),
        (OUT_FOR_DELIVERY, "Out for delivery"),
        (DELIVERED, "Delivered"),
        (CANCELLED, "Cancelled"),
    ]
    FLOW = [PLACED, PREPARING, OUT_FOR_DELIVERY, DELIVERED]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    notes = models.CharField(max_length=255, blank=True)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PLACED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.pk}"

    @property
    def step(self):
        """Index in the delivery flow (for the progress bar); -1 if cancelled."""
        return self.FLOW.index(self.status) if self.status in self.FLOW else -1

    @property
    def can_cancel(self):
        return self.status == self.PLACED


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    food = models.ForeignKey("menu.Food", on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=120)       # snapshot so history survives menu edits
    price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    @property
    def subtotal(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.name}"
