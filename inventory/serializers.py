from decimal import Decimal

from django.db import models as db_models
from rest_framework import serializers
from django.db import transaction


from .models import Inventory, Invoice, InvoiceItem


class InvoiceItemSerializer(serializers.ModelSerializer):
    product_name = serializers.ReadOnlyField(source='product.name')
    product_sku = serializers.ReadOnlyField(source='product.sku')

    class Meta:
        model = InvoiceItem
        fields = [
            'id',
            'product',
            'product_name',
            'product_sku',
            'quantity',
            'unit_price',
            'subtotal',
        ]
        read_only_fields = ['id', 'product_name', 'product_sku', 'subtotal']

    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError('Quantity must be at least 1.')
        return value

    def validate_unit_price(self, value):
        if value < Decimal('0.00'):
            raise serializers.ValidationError('Unit price must be non-negative.')
        return value


class InvoiceSerializer(serializers.ModelSerializer):
    items = InvoiceItemSerializer(many=True)
    created_by_name = serializers.ReadOnlyField(source='created_by.get_full_name')
    customer_name = serializers.ReadOnlyField(source='customer.get_full_name')
    customer_email = serializers.ReadOnlyField(source='customer.email')
    customer_phone = serializers.ReadOnlyField(source='customer.phone')
    customer_company = serializers.ReadOnlyField(source='customer.company_name')
    category_name = serializers.ReadOnlyField(source='customer.category.name')
    created_by = serializers.HiddenField(default=serializers.CurrentUserDefault())


    class Meta:
        model = Invoice
        fields = [
            'id',
            'customer',
            'customer_name',
            'customer_email',
            'customer_phone',
            'customer_company',
            'category_name',
            'items',
            'subtotal',
            'total_amount',
            'notes',
            'created_by',
            'created_by_name',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id', 'created_by_name',
            'customer_name', 'customer_email', 'customer_phone', 'customer_company',
            'category_name',
            'subtotal', 'total_amount',
            'created_at', 'updated_at',
        ]

    def validate_items(self, value):
        if not value or len(value) == 0:
            raise serializers.ValidationError('At least one invoice item is required.')
        product_ids = [item.get('product').id if hasattr(item.get('product'), 'id') else item.get('product') for item in value]
        if len(product_ids) != len(set(product_ids)):
            raise serializers.ValidationError('Duplicate products in invoice items.')
        for item in value:
            product = item.get('product')
            quantity = item.get('quantity')
            if product and quantity and quantity > product.quantity:
                raise serializers.ValidationError(
                    f'Quantity for {product.name} exceeds available stock ({product.quantity} available).'
                )
        return value

    def _restore_item_stock(self, items, user, invoice_ref):
        for item in items:
            product = item.product
            quantity = item.quantity
            product.quantity += quantity
            product.save()
            Inventory.objects.create(
                product=product,
                movement_type='IN',
                quantity=quantity,
                reference=invoice_ref,
                notes=f"Stock returned due to invoice update",
                created_by=user,
            )

    def _deduct_item_stock(self, items_data, user, invoice_ref):
        inventory_records = []
        for item_data in items_data:
            product = item_data['product']
            quantity = item_data['quantity']
            product.quantity -= quantity
            product.save()
            inventory_records.append(Inventory(
                product=product,
                movement_type='OUT',
                quantity=quantity,
                reference=invoice_ref,
                notes=f"Stock deducted for sale",
                created_by=user,
            ))
        Inventory.objects.bulk_create(inventory_records)

    def create(self, validated_data):
        created_by = validated_data.pop('created_by', None) or self.context['request'].user
        items_data = validated_data.pop('items')
        customer = validated_data['customer']

        invoice = Invoice.objects.create(created_by=created_by, **validated_data)

        invoice_items = []
        for item_data in items_data:
            item = InvoiceItem(
                invoice=invoice,
                product=item_data['product'],
                quantity=item_data['quantity'],
                unit_price=item_data['unit_price'],
                subtotal=item_data['quantity'] * item_data['unit_price'],
            )
            invoice_items.append(item)
        created_items = InvoiceItem.objects.bulk_create(invoice_items)

        self._deduct_item_stock(items_data, created_by, f"Invoice #{invoice.id}")

        invoice.calculate_totals()
        invoice.save()

        return invoice

    def update(self, instance, validated_data):
        user = self.context['request'].user
        items_data = validated_data.pop('items', None)

        instance.notes = validated_data.get('notes', instance.notes)
        instance.customer = validated_data.get('customer', instance.customer)
        instance.save()

        if items_data is not None:
            old_items = {item.product_id: item for item in instance.items.all()}
            new_items_map = {}
            items_to_create = []
            items_to_update = []

            for item_data in items_data:
                product = item_data['product']
                new_items_map[product.id] = item_data
                if product.id in old_items:
                    existing_item = old_items[product.id]
                    old_qty = existing_item.quantity
                    new_qty = item_data['quantity']
                    delta = new_qty - old_qty

                    if delta != 0:
                        if delta > 0 and delta > product.quantity:
                            raise serializers.ValidationError(
                                f'Quantity for {product.name} exceeds available stock ({product.quantity} available).'
                            )
                        product.quantity -= delta
                        product.save()
                        Inventory.objects.create(
                            product=product,
                            movement_type='ADJUST',
                            quantity=abs(delta),
                            reference=f"Invoice #{instance.id} update",
                            notes=f"Item quantity adjusted by {delta:+d}",
                            created_by=user,
                        )

                    existing_item.quantity = new_qty
                    existing_item.unit_price = item_data['unit_price']
                    items_to_update.append(existing_item)
                else:
                    if item_data['quantity'] > product.quantity:
                        raise serializers.ValidationError(
                            f'Quantity for {product.name} exceeds available stock ({product.quantity} available).'
                        )
                    items_to_create.append(InvoiceItem(invoice=instance, **item_data))

            removed_items = [item for pid, item in old_items.items() if pid not in new_items_map]
            if removed_items:
                self._restore_item_stock(removed_items, user, f"Invoice #{instance.id} update")

            if items_to_update:
                for it in items_to_update:
                    it.save()
            if items_to_create:
                for it in items_to_create:
                    it.subtotal = it.quantity * it.unit_price
                created_items = InvoiceItem.objects.bulk_create(items_to_create)
                self._deduct_item_stock(
                    [{'product': it.product, 'quantity': it.quantity} for it in created_items],
                    user,
                    f"Invoice #{instance.id} update"
                )

            instance.items.filter(product_id__in=[i.product.id for i in removed_items]).delete()

            instance.calculate_totals()
            instance.save()

        return instance


class InventorySerializer(serializers.ModelSerializer):
    product_name = serializers.ReadOnlyField(source='product.name')
    created_by_name = serializers.ReadOnlyField(source='created_by.get_full_name')
    movement_type_label = serializers.ReadOnlyField(source='get_movement_type_display')

    class Meta:
        model = Inventory
        fields = [
            'id',
            'product',
            'product_name',
            'movement_type',
            'movement_type_label',
            'quantity',
            'reference',
            'notes',
            'created_by',
            'created_by_name',
            'created_at',
        ]
        read_only_fields = ['id', 'product_name', 'created_by_name', 'movement_type_label', 'created_at']

    def validate(self, attrs):
        movement_type = attrs.get('movement_type')
        quantity = attrs.get('quantity')
        product = attrs.get('product')

        if movement_type == 'OUT' and product and quantity > product.quantity:
            raise serializers.ValidationError('Stock out quantity exceeds available stock.')

        return attrs

    def create(self, validated_data):
        user = self.context['request'].user
        product = validated_data['product']
        movement_type = validated_data['movement_type']
        quantity = validated_data['quantity']
        validated_data.pop('created_by', None)
        with transaction.atomic():
            if movement_type == 'IN':
                product.quantity += quantity
            elif movement_type == 'OUT':
                product.quantity -= quantity
            elif movement_type == 'ADJUST':
                product.quantity = quantity

            product.save()

            return Inventory.objects.create(created_by=user, **validated_data)
