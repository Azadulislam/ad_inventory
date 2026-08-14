from django.urls import include, path
from rest_framework import routers

from .views import InventoryViewSet, InvoiceViewSet

router = routers.DefaultRouter()
router.register(r'invoices', InvoiceViewSet, basename='invoice')
router.register(r'inventory', InventoryViewSet, basename='inventory')

urlpatterns = [
    path('', include(router.urls)),
]
