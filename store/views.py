from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import login_required
from .models import Product, Order



def cart(request):
    orders = Order.objects.filter(user=request.user, is_paid=False)
    return render(request, 'store/cart.html', {'orders': orders})

def checkout(request):
    orders = Order.objects.filter(user=request.user, is_paid=False)
    total = sum([o.product.price * o.quantity for o in orders])

    if request.method == "POST":
        orders.update(is_paid=True)
        return redirect('home')

    return render(request, 'store/checkout.html', {'orders': orders, 'total': total})


def product_list(request):
    products = Product.objects.all()
    return render(request, 'store/product_list.html', {'products': products})

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'store/product_detail.html', {'product': product})

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    order, created = Order.objects.get_or_create(
        user=request.user, product=product, is_paid=False
    )
    if not created:
        order.quantity += 1
        order.save()
    return redirect('cart')

@login_required
def cart(request):
    orders = Order.objects.filter(user=request.user, is_paid=False)
    total  = sum(o.product.price * o.quantity for o in orders)
    return render(request, 'store/cart.html', {'orders': orders, 'total': total})

@login_required
def remove_from_cart(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order.delete()
    return redirect('cart')

import stripe
from django.conf import settings

stripe.api_key = settings.STRIPE_SECRET_KEY

@login_required
def checkout(request):
    orders = Order.objects.filter(user=request.user, is_paid=False)
    total_cents = int(sum(o.product.price * o.quantity for o in orders) * 100)

    if request.method == 'POST':
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {'name': 'Your Cart'},
                    'unit_amount': total_cents,
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=request.build_absolute_uri('/success/'),
            cancel_url=request.build_absolute_uri('/cart/'),
        )
        return redirect(session.url)

    return render(request, 'store/checkout.html', {'total': total_cents / 100})

def payment_success(request):
    Order.objects.filter(user=request.user, is_paid=False).update(is_paid=True)
    return render(request, 'store/success.html')