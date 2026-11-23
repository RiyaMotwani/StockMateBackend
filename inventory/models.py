from django.db import models
from django.core.validators import MinValueValidator

# Create your models here.
class Category(models.Model):
    name = models.CharField(max_length = 100, unique = True)

    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length = 150)

    sku = models.CharField(max_length=50, unique = True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name = 'products')
    purchase_price = models.DecimalField(max_digits = 10, decimal_places = 2, validators = [MinValueValidator(0)])
    selling_price = models.DecimalField(max_digits=10, decimal_places=2, validators = [MinValueValidator(0)])
    quantity = models.PositiveIntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(default=5)
    description = models.TextField(blank=True, max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def is_low_stock(self):
        return self.quantity <= self.low_stock_threshold

    def __str__(self):
        return f"{self.name} ({self.sku})"

class StockMovement(models.Model):
    IN = 'IN'
    OUT = 'OUT'

    MOVEMENT_CHOICES = [
        (IN, 'Stock In'),
        (OUT, 'Stock Out'),
    ]

    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='movements')
    movement_type = models.CharField(max_length=3, choices=MOVEMENT_CHOICES)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    prev_qty = models.PositiveIntegerField()
    new_qty = models.PositiveIntegerField()
    note = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return (
            f"{self.product.name} - "
            f"{self.movement_type} - {self.quantity}"
        )

    
