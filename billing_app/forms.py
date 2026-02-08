"""
Forms for the billing application.
"""
from decimal import Decimal
from django import forms
from .models import Product, Denomination


class ProductForm(forms.ModelForm):
    """Form for creating and editing products."""
    class Meta:
        model = Product
        fields = ['name', 'product_id', 'available_stocks', 'price', 'tax_percentage']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Product name'}),
            'product_id': forms.TextInput(attrs={'placeholder': 'e.g. P001'}),
            'available_stocks': forms.NumberInput(attrs={'min': 0}),
            'price': forms.NumberInput(attrs={'min': 0, 'step': '0.01'}),
            'tax_percentage': forms.NumberInput(attrs={'min': 0, 'max': 100, 'step': '0.01'}),
        }

    def __init__(self, *args, **kwargs):
        self.edit_mode = kwargs.pop('edit_mode', False)
        super().__init__(*args, **kwargs)
        if self.edit_mode:
            self.fields['product_id'].disabled = True

    def clean_product_id(self):
        product_id = self.cleaned_data.get('product_id')
        if product_id is None and self.edit_mode and self.instance:
            return self.instance.product_id
        product_id = (product_id or '').strip().upper()
        if not product_id:
            raise forms.ValidationError('Product ID is required.')
        qs = Product.objects.filter(product_id__iexact=product_id)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError(f'Product ID "{product_id}" already exists.')
        return product_id


class BillingForm(forms.Form):
    """Form for creating a new bill."""
    customer_email = forms.EmailField(label='Customer Email', required=True)
    paid_amount = forms.DecimalField(
        label='Amount Paid',
        max_digits=12,
        decimal_places=2,
        min_value=0,
        required=True
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add dynamic fields for product_id and quantity pairs
        # These are handled via JavaScript and request.POST
        pass


def parse_billing_request(request_post):
    """
    Parse product rows and denomination counts from POST data.
    Returns (products_list, denominations_dict)
    products_list: [(product_id, quantity), ...]
    denominations_dict: {denomination_id: count, ...}
    """
    products = []
    i = 0
    while True:
        pid_key = f'product_id_{i}'
        qty_key = f'quantity_{i}'
        if pid_key not in request_post:
            break
        pid = request_post.get(pid_key, '').strip()
        qty = request_post.get(qty_key, '0')
        if pid and qty:
            try:
                products.append((pid, int(qty)))
            except ValueError:
                pass
        i += 1

    denominations = {}
    for denom in Denomination.objects.all():
        key = f'denom_{denom.id}'
        if key in request_post:
            try:
                count = int(request_post.get(key, 0) or 0)
                if count > 0:
                    denominations[denom.id] = count
            except ValueError:
                pass

    return products, denominations
