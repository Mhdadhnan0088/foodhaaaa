from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import Category, Food, Restaurant


def food_list(request):
    foods = Food.objects.filter(available=True, restaurant__is_open=True).select_related("restaurant", "category")
    q = request.GET.get("q", "").strip()
    if q:
        foods = foods.filter(Q(name__icontains=q) | Q(description__icontains=q) | Q(restaurant__name__icontains=q))
    category = request.GET.get("category", "")
    if category.isdigit():
        foods = foods.filter(category_id=int(category))
    restaurant = request.GET.get("restaurant", "")
    if restaurant.isdigit():
        foods = foods.filter(restaurant_id=int(restaurant))

    page = Paginator(foods, 12).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "menu/food_list.html", {
        "page": page,
        "q": q,
        "categories": Category.objects.all(),
        "restaurants": Restaurant.objects.filter(is_open=True),
        "selected_category": category,
        "selected_restaurant": restaurant,
        "querystring": params.urlencode(),
    })


def food_detail(request, pk):
    food = get_object_or_404(Food.objects.select_related("restaurant", "category"), pk=pk, available=True)
    return render(request, "menu/food_detail.html", {"food": food})


def restaurant_list(request):
    return render(request, "menu/restaurant_list.html", {"restaurants": Restaurant.objects.filter(is_open=True)})
