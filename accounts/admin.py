from django.contrib import admin

from .models import Customer, CustomerCategory, CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('email', 'username', 'first_name', 'last_name', 'is_staff', 'is_active')
    search_fields = ('email', 'username', 'first_name', 'last_name')
    list_filter = ('is_staff', 'is_active')


@admin.register(CustomerCategory)
class CustomerCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'created_at', 'updated_at')
    search_fields = ('name', 'description')
    list_filter = ('is_active',)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'category', 'email', 'phone', 'city', 'is_active', 'created_at')
    search_fields = ('first_name', 'last_name', 'company_name', 'email', 'phone', 'city')
    list_filter = ('category', 'is_active', 'city')
    readonly_fields = ('created_at', 'updated_at')
