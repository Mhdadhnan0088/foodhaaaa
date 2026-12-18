from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from cart.cart import Cart

from .forms import CheckoutForm
from .models import Order, OrderItem


@login_required
def checkout(request):
    cart = Cart(request)
    items = cart.items()
    if not items:
        messages.info(request, "Your cart is empty.")
        return redirect("menu:food_list")

    profile = getattr(request.user, "profile", None)
    initial = {
        "full_name": request.user.get_full_name() or request.user.username,
        "phone": getattr(profile, "phone", ""),
        "address": getattr(profile, "address", ""),
    }
    form = CheckoutForm(request.POST or None, initial=initial)
    total = cart.total(items)

    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            order = form.save(commit=False)
            order.user = request.user
            order.total = total
            order.save()
            OrderItem.objects.bulk_create([
                OrderItem(order=order, food=i["food"], name=i["food"].name,
                          price=i["food"].price, quantity=i["quantity"])
                for i in items
            ])
        cart.clear()
        messages.success(request, f"Order #{order.pk} placed successfully!")
        return redirect("orders:detail", pk=order.pk)

    return render(request, "orders/checkout.html", {"form": form, "items": items, "total": total})


@login_required
def order_list(request):
    return render(request, "orders/order_list.html", {"orders": Order.objects.filter(user=request.user)})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order.objects.prefetch_related("items"), pk=pk, user=request.user)
    return render(request, "orders/order_detail.html", {"order": order, "flow": Order.STATUS_CHOICES[:4]})


@login_required
@require_POST
def order_cancel(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    if order.can_cancel:
        order.status = Order.CANCELLED
        order.save(update_fields=["status"])
        messages.success(request, f"Order #{order.pk} cancelled.")
    else:
        messages.error(request, "This order can no longer be cancelled.")
    return redirect("orders:detail", pk=order.pk)
