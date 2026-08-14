from django.urls import include, path
from rest_framework import routers

from .views import CustomerCategoryViewSet, CustomerViewSet, CustomUserViewSet

router = routers.DefaultRouter()
router.register(r'users', CustomUserViewSet, basename='user')
router.register(r'customers/categories', CustomerCategoryViewSet, basename='customer-category')
router.register(r'customers', CustomerViewSet, basename='customer')

urlpatterns = [
    path('', include(router.urls)),
]
