"""
Utility functions for billing calculations.
"""
from decimal import Decimal
from .models import Denomination


def calculate_balance_denominations(balance):
    """
    Calculate the denominations to return to the customer.
    Uses greedy algorithm with available shop denominations.
    Returns list of (denomination_value, count) tuples.
    """
    balance = int(round(balance))
    if balance <= 0:
        return []

    denoms = list(Denomination.objects.all().order_by('-value').values_list('value', flat=True))
    if not denoms:
        return []

    result = []
    remaining = balance
    for val in denoms:
        if remaining <= 0:
            break
        count = remaining // val
        if count > 0:
            result.append((val, count))
            remaining -= count * val

    return result
