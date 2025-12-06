from django.db import models

# Create your models here.

'''
Models file, Here is model Product, which contains info about the product, photos in list and characteristics in dict
'''
class Product(models.Model):
    url = models.URLField(null=True, blank=True)
    name = models.CharField(max_length=255)
    color = models.CharField(max_length=100, null=True, blank=True)
    memory = models.CharField(max_length=50, null=True, blank=True)
    manufacturer = models.CharField(max_length=100, null=True, blank=True)

    price_regular = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    price_discount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    product_code = models.CharField(max_length=100)
    reviews_count = models.IntegerField(null=True, blank=True)

    screen_diagonal = models.CharField(max_length=50, null=True, blank=True)
    screen_resolution = models.CharField(max_length=50, null=True, blank=True)

    photos = models.JSONField(default=list, blank=True)

    characteristics = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.product_code})"