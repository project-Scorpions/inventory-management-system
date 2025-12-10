"""
Tests for Inventory Management System
"""

from django.test import TestCase
from django.contrib.auth.models import User
from .models import Admin, Product, Employee, InventoryBalance

class ProductTestCase(TestCase):
    def setUp(self):
        Product.objects.create(item_name="Test Product", unit="pcs")
    
    def test_product_creation(self):
        """Products are correctly identified"""
        product = Product.objects.get(item_name="Test Product")
        self.assertEqual(product.unit, "pcs")