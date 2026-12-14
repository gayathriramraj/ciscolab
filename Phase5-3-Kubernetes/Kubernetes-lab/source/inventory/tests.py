from django.test import TestCase
from .models import Product

class InventoryTests(TestCase):
    def test_empty_home(self):
        self.assertContains(self.client.get("/"), "No products yet")

    def test_add_and_display(self):
        response = self.client.post("/", {"name": "Monitor", "quantity": 0}, follow=True)
        self.assertEqual(Product.objects.count(), 1)
        self.assertContains(response, "Monitor")
        self.assertContains(response, "Out of stock")

    def test_negative_quantity_rejected(self):
        self.client.post("/", {"name": "Laptop", "quantity": -1})
        self.assertEqual(Product.objects.count(), 0)

    def test_health(self):
        Product.objects.create(name="Mouse", quantity=3)
        self.assertEqual(self.client.get("/health/").json()["products"], 1)
