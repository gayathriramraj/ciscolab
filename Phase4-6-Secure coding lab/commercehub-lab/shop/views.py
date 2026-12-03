import json
from decimal import InvalidOperation
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_POST
from .models import Product, Order
from .services import create_order

@login_required
def index(request):
    return render(request,'shop/index.html',{'products':Product.objects.filter(name__icontains=request.GET.get('q','')), 'safe_render': 'render' in settings.HARDEN})

@login_required
@require_POST
def order(request):
    try:
        data=json.loads(request.body)
        if type(data['quantity']) is not int: raise ValueError('Quantity must be an integer')
        product=get_object_or_404(Product,pk=data['product_id'])
        result=create_order(request.user,product,data['quantity'],data['price'])
        return JsonResponse({'id':result.id,'total':str(result.total)},status=201)
    except (ValueError,KeyError,TypeError,InvalidOperation,OverflowError):
        return JsonResponse({'error':'Invalid order or quantity exceeds stock'},status=400)

@login_required
def detail(request,pk):
    # Training gap: authentication does not imply ownership.
    orders=Order.objects.all()
    if 'ownership' in settings.HARDEN: orders=orders.filter(customer=request.user)
    item=get_object_or_404(orders,pk=pk)
    return JsonResponse({'id':item.id,'customer':item.customer.username,'total':str(item.total)})
