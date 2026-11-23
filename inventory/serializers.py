from rest_framework import serializers
from .models import Category, Product, StockMovement

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id','name']

class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'sku',
            'category',
            'category_name',
            'purchase_price',
            'selling_price',
            'quantity',
            'low_stock_threshold',
            'is_low_stock',
            'description',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'quantity','created_at', 'updated_at']

class StockMovementSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source = 'product.name',
                                         read_only = True)
    class Meta:
        model = StockMovement
        fields = [
            'id',
            'product',
            'product_name',
            'movement_type',
            'quantity',
            'prev_qty',
            'new_qty',  
            'note',
            'created_at',
            ]
        read_only_fields = fields

class StockAdjustmentSerializer(serializers.Serializer):
    movement_type = serializers.ChoiceField(choices=StockMovement.MOVEMENT_CHOICES)
    quantity = serializers.IntegerField(min_value=1)
    note = serializers.CharField(required=False, allow_blank=True)