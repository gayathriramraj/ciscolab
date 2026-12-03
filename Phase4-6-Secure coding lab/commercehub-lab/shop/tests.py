from django.test import TestCase, Client, override_settings
from django.contrib.auth import get_user_model
from .models import Product, Order
class SecurityTests(TestCase):
    def setUp(self):
        U=get_user_model(); self.alice=U.objects.create_user('alice',password='demo'); self.bob=U.objects.create_user('bob',password='demo')
        self.p=Product.objects.create(name='Headphones',price=5000,stock=15)
        self.o=Order.objects.create(customer=self.bob,product=self.p,quantity=1,total=5000)
        self.client.force_login(self.alice)
    def submit(self,quantity=1,price=100):
        return self.client.post('/api/orders/',{'product_id':self.p.id,'quantity':quantity,'price':price},content_type='application/json')
    @override_settings(HARDEN=set())
    def test_baseline_price(self): self.assertEqual(float(self.submit().json()['total']),100)
    @override_settings(HARDEN={'pricing','validation','ownership','csp','headers','render'})
    def test_hardened(self):
        self.assertEqual(float(self.submit().json()['total']),5000)
        self.assertEqual(self.submit(99).status_code,400)
        self.assertEqual(self.client.get(f'/api/orders/{self.o.id}/').status_code,404)
        r=self.client.get('/'); self.assertIn("script-src 'self'",r['Content-Security-Policy']); self.assertEqual(r['X-Frame-Options'],'DENY'); self.assertContains(r,'data-safe="yes"')
    def test_csrf(self):
        c=Client(enforce_csrf_checks=True); c.force_login(self.alice)
        self.assertEqual(c.post('/api/orders/',{},content_type='application/json').status_code,403)
    def test_anonymous(self): self.assertEqual(Client().get('/').status_code,302)
    def test_search_literal(self): self.assertEqual(self.client.get('/',{'q':"' OR 1=1 --"}).status_code,200)
