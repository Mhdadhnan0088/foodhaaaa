from decimal import Decimal

from django.core.management.base import BaseCommand

from menu.models import Category, Food, Restaurant


class Command(BaseCommand):
    help = "Load sample restaurants and food items"

    def handle(self, *args, **options):
        r1, _ = Restaurant.objects.get_or_create(name="Spice Garden", defaults={"address": "MG Road", "description": "North and South Indian favourites"})
        r2, _ = Restaurant.objects.get_or_create(name="Pizza Hub", defaults={"address": "Beach Road", "description": "Wood-fired pizzas and pasta"})
        main, _ = Category.objects.get_or_create(name="Main Course")
        fast, _ = Category.objects.get_or_create(name="Fast Food")
        dessert, _ = Category.objects.get_or_create(name="Dessert")
        items = [
            (r1, main, "Chicken Biryani", "Fragrant basmati rice with spiced chicken", "220.00"),
            (r1, main, "Masala Dosa", "Crisp dosa with potato masala, sambar and chutney", "90.00"),
            (r1, main, "Paneer Butter Masala", "Creamy tomato gravy with paneer cubes", "190.00"),
            (r1, dessert, "Gulab Jamun", "Two warm milk dumplings in sugar syrup", "60.00"),
            (r2, fast, "Margherita Pizza", "Mozzarella, tomato and basil", "250.00"),
            (r2, fast, "Veggie Burger", "Grilled patty with fresh vegetables", "140.00"),
            (r2, main, "Penne Arrabbiata", "Spicy tomato pasta", "210.00"),
            (r2, dessert, "Chocolate Brownie", "Warm brownie with chocolate sauce", "120.00"),
        ]
        for rest, cat, name, desc, price in items:
            Food.objects.get_or_create(restaurant=rest, name=name, defaults={"category": cat, "description": desc, "price": Decimal(price)})
        self.stdout.write(self.style.SUCCESS("Demo data loaded."))
