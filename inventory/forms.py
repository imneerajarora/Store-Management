from django import forms
from .models import Category , Item , Customer , Purchase , Sales



class categoryform(forms.ModelForm):
    class Meta:
        model = Category
        fields = '__all__'



class itemform(forms.ModelForm):
    class Meta:
        model = Item
        fields = '__all__'
        


class customerform(forms.ModelForm):
    class Meta:
        model = Customer
        fields = '__all__'


class purchaseform(forms.ModelForm):
    class Meta:
        model = Purchase
        fields = ['supplier', 'item', 'quantity', 'price', 'total_price']


class salesform(forms.ModelForm):
    class Meta:
        model = Sales
        fields = ['customer', 'item', 'quantity', 'price', 'total_price']
