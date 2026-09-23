from django.urls import path
from . import admin_views

urlpatterns = [
    path('', admin_views.dashboard, name='admin_dashboard'),
    path('login/', admin_views.admin_login, name='admin_login'),
    path('logout/', admin_views.admin_logout, name='admin_logout'),
    path('products/update/', admin_views.product_update, name='admin_product_update'),
    path('products/delete/', admin_views.product_delete, name='admin_product_delete'),
    path('orders/status/', admin_views.order_status, name='admin_order_status'),
    path('payments/confirm/', admin_views.payment_confirm, name='admin_payment_confirm'),
    path('orders/delete/', admin_views.order_delete, name='admin_order_delete'),
    path('users/toggle/', admin_views.user_toggle, name='admin_user_toggle'),
    path('users/delete/', admin_views.user_delete, name='admin_user_delete'),
    path('contacts/status/', admin_views.contact_status, name='admin_contact_status'),
    path('contacts/reply/', admin_views.contact_reply, name='admin_contact_reply'),
    path('contacts/delete/', admin_views.contact_delete, name='admin_contact_delete'),
    path('carts/delete/', admin_views.cart_delete, name='admin_cart_delete'),
]
