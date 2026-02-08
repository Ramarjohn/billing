"""
Celery tasks for async operations.
"""
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from celery import shared_task
from .models import Purchase


@shared_task
def send_invoice_email(purchase_id):
    """
    Send invoice to customer email asynchronously.
    """
    try:
        purchase = Purchase.objects.get(id=purchase_id)
    except Purchase.DoesNotExist:
        return

    subject = f'Invoice for Purchase #{purchase.id}'
    html_content = render_to_string('billing_app/email_invoice.html', {
        'purchase': purchase,
    })
    text_content = strip_tags(html_content)

    email = EmailMultiAlternatives(
        subject=subject,
        body=text_content,
        from_email=None,
        to=[purchase.customer_email],
    )
    email.attach_alternative(html_content, 'text/html')
    email.send()

    purchase.invoice_sent = True
    purchase.save(update_fields=['invoice_sent'])
