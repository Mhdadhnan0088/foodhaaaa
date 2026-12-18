from decimal import Decimal

from menu.models import Food

SESSION_KEY = "cart"
MAX_QTY = 20


class Cart:
    """Session-based shopping cart: {food_id: quantity}."""

    def __init__(self, request):
        self.session = request.session
        self.data = self.session.setdefault(SESSION_KEY, {})

    def _save(self):
        self.session.modified = True

    def add(self, food, quantity=1, override=False):
        key = str(food.id)
        qty = quantity if override else self.data.get(key, 0) + quantity
        if qty <= 0:
            self.data.pop(key, None)
        else:
            self.data[key] = min(qty, MAX_QTY)
        self._save()

    def remove(self, food):
        self.data.pop(str(food.id), None)
        self._save()

    def clear(self):
        self.session[SESSION_KEY] = {}
        self._save()

    def items(self):
        foods = Food.objects.filter(id__in=self.data.keys(), available=True).select_related("restaurant")
        return [
            {"food": f, "quantity": self.data[str(f.id)], "subtotal": f.price * self.data[str(f.id)]}
            for f in foods
        ]

    def total(self, items=None):
        items = self.items() if items is None else items
        return sum((i["subtotal"] for i in items), Decimal("0.00"))

    def __len__(self):
        return sum(self.data.values())
