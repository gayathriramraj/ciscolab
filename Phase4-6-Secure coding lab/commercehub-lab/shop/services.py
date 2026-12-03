from decimal import Decimal
from django.conf import settings
from .models import Order

def create_order(user, product, quantity, submitted_price):
    # Training gap: the baseline accepts client-provided pricing.
    price = product.price if 'pricing' in settings.HARDEN else Decimal(str(submitted_price))
    # Basic bounds always enforced; add stock validation as a lab control.
    if not 1 <= quantity <= 100 or not price.is_finite() or not 0 <= price <= 1000000:
        raise ValueError('Invalid quantity or price')
    if 'validation' in settings.HARDEN and quantity > product.stock:
        raise ValueError('Quantity exceeds stock')
    return Order.objects.create(customer=user,product=product,quantity=quantity,total=price*quantity)
