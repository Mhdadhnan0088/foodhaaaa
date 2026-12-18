from django.contrib import admin

from .models import Category, Food, Restaurant


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ("name", "address", "is_open")
    list_editable = ("is_open",)
    search_fields = ("name", "address")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):
    list_display = ("name", "restaurant", "category", "price", "available")
    list_editable = ("price", "available")
    list_filter = ("restaurant", "category", "available")
    search_fields = ("name", "description")
