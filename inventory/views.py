
# Create your views here.
from decimal import Decimal

from django.db.models import (
    Sum,
    F,
    DecimalField,
    ExpressionWrapper,
)

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView

from .models import Category, Product
from .serializers import (
    CategorySerializer,
    ProductSerializer,
    StockMovementSerializer,
    StockAdjustmentSerializer,
)
from .services import adjust_stock as adjust_stock_service

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all().order_by('name')
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related('category').all().order_by('-created_at')
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

    @action(detail=False, methods=['get'], url_path='low-stock')
    def low_stock(self, request):
        products = self.get_queryset().filter(quantity__lte=F('low_stock_threshold'))
        serializer = self.get_serializer(products, many=True)

        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='adjust-stock')
    def adjust_stock_action(self, request, pk=None):
        product = self.get_object()
        serializer = StockAdjustmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        movement = adjust_stock_service(
            product_id=product.id,
            movement_type=serializer.validated_data['movement_type'],
            quantity=serializer.validated_data['quantity'],
            note=serializer.validated_data.get('note', '')
        )
        response_serializer = StockMovementSerializer(movement)

        return Response(response_serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'], url_path='history')
    def history(self, request, pk=None):
        product = self.get_object()
        movements = product.movements.all()
        serializer = StockMovementSerializer(movements, many=True)

        return Response(serializer.data)

    def get_serializer_class(self):
        if self.action == 'adjust_stock_action':
            return StockAdjustmentSerializer

        return ProductSerializer

class DashboardView(APIView):
    permission_classes = [AllowAny]
    def get(self, request):
        products = Product.objects.all()
        total_prods = products.count()
        total_stock_units = products.aggregate(total = Sum('quantity'))['total'] or 0
        low_stock_count = products.filter(quantity__lte=F('low_stock_threshold')).count()
        inventory_val_exp = ExpressionWrapper(F('quantity') * F('purchase_price'), output_field=DecimalField(
            max_digits=10, decimal_places=2
        ))
        inventory_val = products.aggregate(total=Sum(inventory_val_exp))['total'] or Decimal('0.00')

        data = {
            'total_products' : total_prods,
            'total_stock_units' : total_stock_units,
            'low_stock_count' : low_stock_count,
            'inventory_value' : inventory_val,
        }

        return Response(data)
