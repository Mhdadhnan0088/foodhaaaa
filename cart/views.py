from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from menu.models import Food

from .cart import Cart


def _qty(request, default=1):
    try:
        return int(request.POST.get("quantity", default))
    except (TypeError, ValueError):
        return default


def cart_detail(request):
    cart = Cart(request)
    items = cart.items()
    return render(request, "cart/detail.html", {"items": items, "total": cart.total(items)})


@require_POST
def cart_add(request, food_id):
    food = get_object_or_404(Food, pk=food_id, available=True)
    Cart(request).add(food, _qty(request))
    nxt = request.POST.get("next", "")
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return redirect(nxt)
    return redirect("cart:detail")


@require_POST
def cart_update(request, food_id):
    food = get_object_or_404(Food, pk=food_id)
    Cart(request).add(food, _qty(request), override=True)
    return redirect("cart:detail")


@require_POST
def cart_remove(request, food_id):
    food = get_object_or_404(Food, pk=food_id)
    Cart(request).remove(food)
    return redirect("cart:detail")
