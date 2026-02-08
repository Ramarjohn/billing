"""
Views for the billing application.
"""
from decimal import Decimal
from django.db.models.deletion import ProtectedError
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from .models import Product, Denomination, Purchase, PurchaseItem, PurchaseDenomination
from .forms import BillingForm, ProductForm, parse_billing_request
from .tasks import send_invoice_email
from .utils import calculate_balance_denominations


def billing_page(request):
    """Page 1: Billing form with dynamic product rows and denominations."""
    products = Product.objects.all()
    denominations = Denomination.objects.all().order_by('-value')

    if request.method == 'POST':
        form = BillingForm(request.POST)
        if form.is_valid():
            customer_email = form.cleaned_data['customer_email']
            paid_amount = form.cleaned_data['paid_amount']
            products_list, denominations_dict = parse_billing_request(request.POST)

            if not products_list:
                messages.error(request, 'Please add at least one product to the bill.')
                return render(request, 'billing_app/billing_page.html', {
                    'form': form,
                    'products': products,
                    'denominations': denominations,
                })

            errors = []
            purchase = Purchase(customer_email=customer_email, paid_amount=paid_amount)
            purchase.save()

            for product_id, quantity in products_list:
                product_id = product_id.strip()
                if not product_id:
                    continue
                try:
                    product = Product.objects.get(product_id__iexact=product_id)
                except Product.DoesNotExist:
                    errors.append(f'Product {product_id} not found.')
                    continue
                if product.available_stocks < quantity:
                    errors.append(f'Insufficient stock for {product.name}. Available: {product.available_stocks}')
                    continue

                PurchaseItem.objects.create(
                    purchase=purchase,
                    product=product,
                    quantity=quantity,
                    unit_price=product.price,
                    tax_percentage=product.tax_percentage,
                )
                product.available_stocks -= quantity
                product.save(update_fields=['available_stocks'])

            for denom_id, count in denominations_dict.items():
                denom = Denomination.objects.get(id=denom_id)
                PurchaseDenomination.objects.create(
                    purchase=purchase,
                    denomination=denom,
                    count=count,
                )

            if errors:
                for e in errors:
                    messages.warning(request, e)

            # Trigger async email via Celery (falls back to sync if Redis unavailable)
            try:
                send_invoice_email.delay(purchase.id)
                messages.success(request, 'Bill generated. Invoice will be sent to the customer email.')
            except Exception:
                send_invoice_email(purchase.id)
                messages.success(request, 'Bill generated. Invoice sent to the customer email.')

            return redirect('bill_summary', purchase_id=purchase.id)
        else:
            messages.error(request, 'Please correct the form errors.')
    else:
        form = BillingForm()

    return render(request, 'billing_app/billing_page.html', {
        'form': form,
        'products': products,
        'denominations': denominations,
    })


def bill_summary(request, purchase_id):
    """Page 2: Bill summary with calculations and balance denominations."""
    purchase = get_object_or_404(Purchase, id=purchase_id)
    balance = purchase.balance_to_return
    balance_denoms = calculate_balance_denominations(balance) if balance > 0 else []

    return render(request, 'billing_app/bill_summary.html', {
        'purchase': purchase,
        'balance_denoms': balance_denoms,
    })


def customer_purchases(request):
    """List previous purchases - filter by customer email."""
    email = request.GET.get('email', '').strip()
    purchases = Purchase.objects.filter(customer_email=email).order_by('-created_at') if email else []

    return render(request, 'billing_app/customer_purchases.html', {
        'email': email,
        'purchases': purchases,
    })


def purchase_detail(request, purchase_id):
    """View details of a specific purchase (items purchased)."""
    purchase = get_object_or_404(Purchase, id=purchase_id)
    return render(request, 'billing_app/purchase_detail.html', {
        'purchase': purchase,
    })


def product_list(request):
    """List all products."""
    products = Product.objects.all().order_by('product_id')
    return render(request, 'billing_app/product_list.html', {'products': products})


def product_create(request):
    """Create a new product."""
    if request.method == 'POST':
        form = ProductForm(request.POST, edit_mode=False)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product created successfully.')
            return redirect('product_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProductForm(edit_mode=False)
    return render(request, 'billing_app/product_form.html', {
        'form': form,
        'title': 'Add Product',
    })


def product_update(request, pk):
    """Edit an existing product."""
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product, edit_mode=True)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully.')
            return redirect('product_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProductForm(instance=product, edit_mode=True)
    return render(request, 'billing_app/product_form.html', {
        'form': form,
        'product': product,
        'title': 'Edit Product',
    })


def product_delete(request, pk):
    """Delete a product."""
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        try:
            product.delete()
            messages.success(request, 'Product deleted successfully.')
            return redirect('product_list')
        except ProtectedError:
            messages.error(request, f'Cannot delete "{product.name}" - it has been used in purchases.')
            return redirect('product_list')
    return render(request, 'billing_app/product_confirm_delete.html', {'product': product})


def product_lookup(request):
    """AJAX endpoint to get product details by product_id."""
    product_id = request.GET.get('product_id', '').strip()
    if not product_id:
        return JsonResponse({'found': False})
    try:
        product = Product.objects.get(product_id__iexact=product_id)
        return JsonResponse({
            'found': True,
            'name': product.name,
            'price': str(product.price),
            'tax_percentage': str(product.tax_percentage),
            'available_stocks': product.available_stocks,
        })
    except Product.DoesNotExist:
        return JsonResponse({'found': False})
