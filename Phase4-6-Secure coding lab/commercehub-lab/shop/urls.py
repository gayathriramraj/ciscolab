from django.urls import path
from . import views
urlpatterns=[path('',views.index),path('api/orders/',views.order),path('api/orders/<int:pk>/',views.detail)]
