from rest_framework import serializers

from .models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.ReadOnlyField(source='category.name')
    created_by_name = serializers.ReadOnlyField(source='created_by.get_full_name')
    created_by = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = Product
        fields = [
            'id',
            'category',
            'category_name',
            'created_by',
            'created_by_name',
            'name',
            'sku',
            'description',
            'price',
            'quantity',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'category_name', 'created_by_name', 'created_at', 'updated_at']
