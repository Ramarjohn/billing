"""
URL configuration for billing app.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('', views.billing_page, name='billing_page'),
    path('bill/<int:purchase_id>/', views.bill_summary, name='bill_summary'),
    path('products/', views.product_list, name='product_list'),
    path('products/add/', views.product_create, name='product_create'),
    path('products/<int:pk>/edit/', views.product_update, name='product_update'),
    path('products/<int:pk>/delete/', views.product_delete, name='product_delete'),
    path('purchases/', views.customer_purchases, name='customer_purchases'),
    path('purchases/<int:purchase_id>/', views.purchase_detail, name='purchase_detail'),
    path('api/product-lookup/', views.product_lookup, name='product_lookup'),
]
