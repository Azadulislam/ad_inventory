from django.contrib import admin

from .models import Inventory, Invoice, InvoiceItem


class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 1
    fields = ('product', 'quantity', 'unit_price', 'subtotal')
    readonly_fields = ('subtotal',)


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'item_count', 'subtotal', 'total_amount', 'created_by', 'created_at')
    search_fields = (
        'customer__first_name', 'customer__last_name', 'customer__company_name',
        'customer__email', 'customer__phone',
        'items__product__name', 'created_by__email',
    )
    list_filter = ('created_at', 'customer__category')
    readonly_fields = ('subtotal', 'total_amount', 'created_at', 'updated_at')
    inlines = [InvoiceItemInline]

    def item_count(self, obj):
        return obj.items.count()
    item_count.short_description = 'Items'


@admin.register(InvoiceItem)
class InvoiceItemAdmin(admin.ModelAdmin):
    list_display = ('invoice', 'product', 'quantity', 'unit_price', 'subtotal', 'created_at')
    search_fields = ('invoice__id', 'product__name', 'product__sku')
    list_filter = ('created_at',)
    readonly_fields = ('subtotal', 'created_at', 'updated_at')


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'movement_type', 'quantity', 'reference', 'created_by', 'created_at')
    list_filter = ('movement_type', 'created_at')
    search_fields = ('product__name', 'reference', 'notes', 'created_by__email')
    readonly_fields = ('created_at',)
