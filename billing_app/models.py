"""
Database models for the billing system.
"""
from decimal import Decimal
from django.db import models


class Product(models.Model):
    """Product with inventory tracking."""
    name = models.CharField(max_length=255)
    product_id = models.CharField(max_length=50, unique=True, db_index=True)
    available_stocks = models.PositiveIntegerField(default=0)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('0'))

    class Meta:
        ordering = ['product_id']

    def __str__(self):
        return f"{self.product_id} - {self.name}"


class Denomination(models.Model):
    """Currency denominations available in the shop."""
    value = models.PositiveIntegerField(unique=True)
    label = models.CharField(max_length=50, blank=True)

    class Meta:
        ordering = ['-value']

    def __str__(self):
        return f"₹{self.value}" if not self.label else self.label

    def save(self, *args, **kwargs):
        if not self.label:
            self.label = f"₹{self.value}"
        super().save(*args, **kwargs)


class Purchase(models.Model):
    """A customer purchase/bill."""
    customer_email = models.EmailField()
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    invoice_sent = models.BooleanField(default=False)

    def __str__(self):
        return f"Purchase #{self.id} - {self.customer_email}"

    @property
    def subtotal(self):
        return sum(item.line_total for item in self.items.all())

    @property
    def total_tax(self):
        return sum(item.tax_amount for item in self.items.all())

    @property
    def total_amount(self):
        return self.subtotal + self.total_tax

    @property
    def balance_to_return(self):
        return self.paid_amount - self.total_amount


class PurchaseItem(models.Model):
    """Line item in a purchase."""
    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('0'))

    class Meta:
        unique_together = ['purchase', 'product']

    @property
    def line_subtotal(self):
        return self.unit_price * self.quantity

    @property
    def tax_amount(self):
        return self.line_subtotal * (self.tax_percentage / Decimal('100'))

    @property
    def line_total(self):
        return self.line_subtotal + self.tax_amount


class PurchaseDenomination(models.Model):
    """Denominations received from customer for a purchase."""
    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, related_name='received_denominations')
    denomination = models.ForeignKey(Denomination, on_delete=models.PROTECT)
    count = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ['purchase', 'denomination']
