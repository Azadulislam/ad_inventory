from django.db.models import Count, Sum, Value
from decimal import Decimal
from django.db.models.functions import Coalesce
from rest_framework import filters, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from products.models import Product

from .models import Inventory, Invoice, InvoiceItem
from .permissions import InvoicePermission, IsStaffOrReadOnly
from .serializers import InventorySerializer, InvoiceSerializer


class InvoiceViewSet(viewsets.ModelViewSet):
    queryset = Invoice.objects.select_related(
        'customer', 'customer__category', 'created_by'
    ).prefetch_related(
        'items', 'items__product'
    ).all()
    serializer_class = InvoiceSerializer
    permission_classes = [InvoicePermission]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = [
        'customer__first_name', 'customer__last_name', 'customer__company_name',
        'customer__email', 'customer__phone',
        'items__product__name', 'created_by__email', 'notes',
    ]
    ordering_fields = ['created_at', 'total_amount', 'subtotal']

    def get_queryset(self):
        queryset = super().get_queryset()
        customer_id = self.request.query_params.get('customer')
        product_name = self.request.query_params.get('product')
        category_id = self.request.query_params.get('customer_category')
        if customer_id:
            queryset = queryset.filter(customer_id=customer_id)
        if product_name:
            queryset = queryset.filter(items__product__name__icontains=product_name).distinct()
        if category_id:
            queryset = queryset.filter(customer__category_id=category_id)
        return queryset

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated], url_path='summary')
    def summary(self, request):
        invoice_qs = self.get_queryset()
        totals = invoice_qs.aggregate(
            total_invoices=Coalesce(Count('id'), Value(0)),
            total_subtotal=Coalesce(Sum('subtotal'), Decimal(0.00)),
            total_sales=Coalesce(Sum('total_amount'), Decimal(0.00)),
        )
        from django.db.models import F as DF
        total_products_sold = InvoiceItem.objects.filter(
            invoice__in=invoice_qs
        ).aggregate(
            total=Coalesce(Sum('quantity'), Value(0))
        )['total']
        totals['total_products_sold'] = total_products_sold
        print(totals)
        return Response(totals)

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated], url_path='top-customers')
    def top_customers(self, request):
        from django.db.models import F as DF
        limit = int(request.query_params.get('limit', 10))
        invoice_qs = self.get_queryset()
        qs = (
            invoice_qs
            .values('customer_id')
            .annotate(
                customer_name=DF('customer__first_name') + DF('customer__last_name'),
                company=DF('customer__company_name'),
                total_spent=Sum('total_amount'),
                invoice_count=Count('id'),
            )
            .order_by('-total_spent')[:limit]
        )
        results = list(qs)
        invoice_ids = list(invoice_qs.values_list('id', flat=True))
        customer_item_qty = dict(
            InvoiceItem.objects.filter(invoice_id__in=invoice_ids)
            .values('invoice__customer_id')
            .annotate(total_qty=Sum('quantity'))
            .values_list('invoice__customer_id', 'total_qty')
        )
        for entry in results:
            entry['items_purchased'] = customer_item_qty.get(entry['customer_id'], 0)
        return Response(results)


class InventoryViewSet(viewsets.ModelViewSet):
    queryset = Inventory.objects.select_related('product', 'created_by').all()
    serializer_class = InventorySerializer
    permission_classes = [IsStaffOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['product__name', 'reference', 'notes', 'created_by__email']
    ordering_fields = ['created_at', 'quantity', 'movement_type']
    http_method_names = ['get', 'post', 'head', 'options']

    def get_queryset(self):
        queryset = super().get_queryset()
        product_id = self.request.query_params.get('product')
        movement_type = self.request.query_params.get('type')
        if product_id:
            queryset = queryset.filter(product_id=product_id)
        if movement_type:
            queryset = queryset.filter(movement_type=movement_type.upper())
        return queryset

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated], url_path='stock-summary')
    def stock_summary(self, request):
        low_stock_threshold = int(request.query_params.get('threshold', 10))
        products = Product.objects.filter(is_active=True)
        total_products = products.count()
        total_stock_value = sum(p.quantity * float(p.price) for p in products)
        low_stock_products = products.filter(quantity__lt=low_stock_threshold).count()
        out_of_stock = products.filter(quantity=0).count()

        totals = {
            'total_products': total_products,
            'total_stock_value': round(total_stock_value, 2),
            'low_stock_products': low_stock_products,
            'out_of_stock_products': out_of_stock,
            'low_stock_threshold': low_stock_threshold,
        }
        totals['total_stock_quantity'] = products.aggregate(
            total=Coalesce(Sum('quantity'), Value(0))
        )['total']

        return Response(totals)
