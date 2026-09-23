from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('glasses/', views.glasses, name='glasses'),
    path('lenses/', views.lenses, name='lenses'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),

    path('remove-order/', views.remove_order, name='remove_order'),
    path('orders/count/', views.order_count, name='order_count'),
    path('orders/', views.user_orders, name='user_orders'),
    path('cart/', views.cart_get, name='cart_get'),
    path('cart/add/', views.cart_add, name='cart_add'),
    path('cart/update/', views.cart_update, name='cart_update'),
    path('cart/remove/', views.cart_remove, name='cart_remove'),
    path('cart/clear/', views.cart_clear, name='cart_clear'),

    path('create-manual-checkout/', views.create_manual_checkout, name='create_manual_checkout'),
    path('manual-payment/', views.manual_payment, name='manual_payment'),
    path('submit-manual-payment/', views.submit_manual_payment, name='submit_manual_payment'),
]