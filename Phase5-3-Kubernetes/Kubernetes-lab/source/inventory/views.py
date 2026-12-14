import socket
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods, require_GET
from .forms import ProductForm
from .models import Product

@require_http_methods(["GET", "POST"])
def home(request):
    form = ProductForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("home")
    return render(request, "inventory/index.html", {
        "form": form,
        "products": Product.objects.order_by("id"),
        "hostname": socket.gethostname(),
    })

@require_GET
def health(request):
    return JsonResponse({"status": "ok", "container": socket.gethostname(),
                         "products": Product.objects.count()})
