from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from shop.models import Product,Order
class Command(BaseCommand):
    def handle(self,*args,**kwargs):
        users=[]
        for name in ['alice','bob']:
            user,_=get_user_model().objects.get_or_create(username=name)
            user.set_password('LocalDemo123!'); user.save(); users.append(user)
        for name,price,stock in [('Headphones',5000,15),('Keyboard',1500,10),('Mouse',800,20),('Monitor',12000,8)]:
            Product.objects.get_or_create(name=name,defaults={'price':price,'stock':stock})
        p=Product.objects.get(name='Headphones')
        for u in users: Order.objects.get_or_create(customer=u,product=p,quantity=1,total=p.price)
        self.stdout.write('Demo users: alice / bob; password LocalDemo123!')
        self.stdout.write(str(list(Order.objects.values('id','customer__username','total'))))
