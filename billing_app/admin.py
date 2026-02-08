"""
Admin configuration for Billing app.
"""
from django.contrib import admin
from .models import Product, Denomination, Purchase, PurchaseItem, PurchaseDenomination


class PurchaseItemInline(admin.TabularInline):
    model = PurchaseItem
    extra = 0


class PurchaseDenominationInline(admin.TabularInline):
    model = PurchaseDenomination
    extra = 0


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['product_id', 'name', 'available_stocks', 'price', 'tax_percentage']
    search_fields = ['product_id', 'name']


@admin.register(Denomination)
class DenominationAdmin(admin.ModelAdmin):
    list_display = ['value', 'label']


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer_email', 'paid_amount', 'created_at', 'invoice_sent']
    list_filter = ['created_at', 'invoice_sent']
    search_fields = ['customer_email']
    inlines = [PurchaseItemInline, PurchaseDenominationInline]
