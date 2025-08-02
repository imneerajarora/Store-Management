from django.contrib import admin
from .models import Category , Item , Inventory , Customer , Purchase , Sales

# Register your models here.

admin.site.register(Category)
admin.site.register(Item)
admin.site.register(Inventory)
admin.site.register(Customer)
admin.site.register(Purchase)
admin.site.register(Sales)


