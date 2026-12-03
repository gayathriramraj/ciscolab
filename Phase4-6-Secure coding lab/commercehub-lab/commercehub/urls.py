from django.urls import path, include
from django.contrib.auth import views
urlpatterns = [path('login/',views.LoginView.as_view(template_name='shop/login.html')),path('logout/',views.LogoutView.as_view()),path('',include('shop.urls'))]
