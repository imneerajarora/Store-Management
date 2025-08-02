from django.db import models
from django.core.validators import MinValueValidator

# Create your models here.

class Category(models.Model):
    category_name = models.CharField(max_length=50, unique=True)


    def __str__(self):
        return self.category_name
    

class Item(models.Model):
    item_name = models.CharField( max_length=50, unique=True)
    price = models.DecimalField( max_digits=10, decimal_places=2,validators=[MinValueValidator(0)])
    item_type = models.ForeignKey(Category, on_delete=models.SET_NULL , null=True)
    

    def __str__(self):
        return f"{self.item_name} - {self.item_type}"
    

class Inventory(models.Model):
    item = models.ForeignKey(Item,  on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=0)
    restocked_last = models.DateTimeField( auto_now=True)

    def __str__(self):
        return f"{self.item.item_name} - {self.quantity} in stock"
    

class Customer(models.Model):
    customer_name = models.CharField( max_length=50)
    phone = models.PositiveIntegerField( blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.customer_name
    

class Purchase(models.Model):
    item = models.ForeignKey(Item,  on_delete=models.SET_NULL, null=True)
    supplier = models.CharField( max_length=50)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    purchase_date = models.DateTimeField(auto_now_add=True)
    price = models.DecimalField( max_digits=10, decimal_places=2)
    total_price = models.DecimalField( max_digits=15, decimal_places=2)

    def save(self , *args , **kwargs):
        self.total_price = self.price * self.quantity
        super().save(*args , **kwargs)

        inventory = Inventory.objects.get(item=self.item)
        inventory.quantity += self.quantity
        inventory.item.price = self.price
        inventory.save()

    def __str__(self):
        return f"{self.supplier} - {self.quantity} @ {self.price} on {self.purchase_date}"
    


class Sales(models.Model):
    item = models.ForeignKey(Item, on_delete=models.SET_NULL, null=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, null=True)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    sale_date = models.DateTimeField(auto_now_add=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=15, decimal_places=2)


    def save(self, *args , **kwargs):
        self.total_price = self.price * self.quantity
        super().save(*args , **kwargs)

        inventory = Inventory.objects.get(item=self.item)
        inventory.quantity -= self.quantity
        inventory.save()


    def __str__(self):
        return f"{self.customer} - {self.item} - {self.quantity} @ {self.price}"


    