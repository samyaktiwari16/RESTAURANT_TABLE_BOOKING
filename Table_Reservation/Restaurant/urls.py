from django.urls import path,include
from . import views


urlpatterns = [
    path('',views.index,name = 'index'), 
    path('menu',views.menu,name = 'menu'),
    path('reservation/',views.reservation,name = "reservation"),
    path('stripe/webhook/', views.stripe_webhook, name = 'stripe-webhook'),

]

