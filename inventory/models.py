from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Sum


class Invoice(models.Model):
    customer = models.ForeignKey(
        'accounts.Customer',
        related_name='invoices',
        on_delete=models.PROTECT,
    )
    created_by = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.PROTECT,
    )
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def calculate_totals(self):
        items_agg = self.items.aggregate(
            subtotal_sum=Sum('subtotal')
        )
        self.subtotal = items_agg['subtotal_sum'] or 0
        self.total_amount = self.subtotal

    def save(self, *args, **kwargs):
        if self.pk:
            self.calculate_totals()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Invoice {self.id} - {self.customer}"


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(
        Invoice,
        related_name='items',
        on_delete=models.CASCADE,
    )
    product = models.ForeignKey(
        'products.Product',
        related_name='invoice_items',
        on_delete=models.PROTECT,
    )
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']
        unique_together = [['invoice', 'product']]

    def save(self, *args, **kwargs):
        self.subtotal = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product.name} x{self.quantity}"


STOCK_MOVEMENT_TYPES = [
    ('IN', 'Stock In'),
    ('OUT', 'Stock Out'),
    ('ADJUST', 'Adjustment'),
]


class Inventory(models.Model):
    product = models.ForeignKey(
        'products.Product',
        related_name='inventory_movements',
        on_delete=models.PROTECT,
    )
    movement_type = models.CharField(max_length=10, choices=STOCK_MOVEMENT_TYPES)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    reference = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.PROTECT,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Inventory movements'

    def __str__(self):
        return f"{self.get_movement_type_display()} - {self.product.name} x{self.quantity}"
