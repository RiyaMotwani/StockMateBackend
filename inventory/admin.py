from django.contrib import admin
from .models import Category, Product, StockMovement

# Register your models here.
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['id','name']
    search_fields = ['name']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'name',
        'sku',
        'category',
        'quantity',
        'purchase_price',
        'selling_price',
        'low_stock_threshold',
        'is_low_stock',
        'created_at',
        'updated_at',
    ]

    list_filter = ['category', 'created_at', 'updated_at']
    search_fields = ['name', 'sku']

@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'product',
        'movement_type',
        'quantity',
        'prev_qty',
        'new_qty',
        'note',
        'created_at',
    ]
    search_fields = ['product__name', 'product__sku']
    list_filter = ['movement_type', 'created_at']
    readonly_fields = ['prev_qty','new_qty','created_at', 'product', 'movement_type','quantity','note']
    ordering = ['-created_at']