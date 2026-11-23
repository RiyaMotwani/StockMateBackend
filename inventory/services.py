from django.db import transaction
from rest_framework.exceptions import ValidationError
from .models import Product, StockMovement

@transaction.atomic
def adjust_stock(product_id, movement_type, quantity, note=''):
    if (quantity <= 0):
        raise ValidationError("Quantity must be greater than 0.")

    try:
        product = Product.objects.select_for_update().get(id=product_id)
    except Product.DoesNotExist:
        raise ValidationError("Product not found.")

    prev_qty = product.quantity
    if movement_type == StockMovement.IN:
        new_qty = prev_qty + quantity
    elif movement_type == StockMovement.OUT:
        if quantity > prev_qty:
            raise ValidationError("Insufficient stock.")
        new_qty = prev_qty - quantity
    else:
        raise ValidationError("Invalid operation type.")
    product.quantity = new_qty
    product.save(update_fields=['quantity', 'updated_at'])

    movement = StockMovement.objects.create(
        product = product,
        movement_type = movement_type,
        quantity = quantity,
        prev_qty = prev_qty,
        new_qty = new_qty,  
        note = note
    )

    return movement
    
