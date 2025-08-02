from django.shortcuts import render , redirect , get_object_or_404
from .forms import categoryform , itemform
from django.contrib import messages
from .models import Category , Item , Inventory , Customer , Purchase , Sales
import json
from django.http import JsonResponse 
from django.views.decorators.csrf import  csrf_exempt
from django.db.models import Count , Sum
from django.db import transaction

def index(request):
    return render(request, 'base.html')

def AddCategory(request):
    categorylist = Category.objects.all()
    if request.method == 'POST':
        form = categoryform(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request , 'category added successfully!')
            return redirect('categoryadd')
        else:
            messages.error(request , 'category not added!')
    else:
        form = categoryform()
    return render(request, 'categoryadd.html',{'form':'form', 'categorylist':categorylist})

def deletecategory(request,id):
    category = get_object_or_404(Category, id=id)
    category.delete()
    messages.success(request,'Category deleted successfully!')
    return redirect('categoryadd')

@csrf_exempt
def add_item(request, item_id=None):
    if request.method == 'GET':
        categories = Category.objects.all()
        item_data = None
        
        if item_id:
            try:
                item = Item.objects.get(id=item_id)
                inventory = Inventory.objects.filter(item=item).first()
                
                item_data = {
                    'item_name': item.item_name,
                    'price': str(item.price),
                    'item_type_id': item.item_type.id if item.item_type else '',
                    'initial_quantity': inventory.quantity if inventory else 0,
                    'is_edit': True
                }
              
            except Item.DoesNotExist:
                pass
        
        return render(request, 'additem.html', {
            'categories': categories,
            'item_data': item_data,
            'item_id': item_id
        })

    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            required_fields = ['item_name', 'price', 'item_type_id']
            for field in required_fields:
                if field not in data:
                    return JsonResponse({'error': f'Missing required field: {field}'}, status=400)
            
            item_id = data.get('item_id')
            
            if item_id:
                try:
                    item = Item.objects.get(id=item_id)
                    item.item_name = data['item_name']
                    item.price = data['price']
                    item.item_type_id = data['item_type_id']
                    item.save()
                    
                    inventory, created = Inventory.objects.get_or_create(item=item)
                    inventory.quantity = data.get('initial_quantity', inventory.quantity)
                    inventory.save()
                    
                    return JsonResponse({
                        'success': True, 
                        'message': 'Item updated successfully!',
                        'item_id': item.id
                    })
                except Item.DoesNotExist:
                    return JsonResponse({'error': 'Item not found'}, status=404)
                
            else:
                item = Item.objects.create(
                    item_name=data['item_name'],
                    price=data['price'],
                    item_type_id=data['item_type_id']
                )
                
                Inventory.objects.create(
                    item=item,
                    quantity=data.get('initial_quantity', 0)
                )
                
                return JsonResponse({
                    'success': True, 
                    'message': 'Item added successfully!',
                    'item_id': item.id
                })
                
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)
    
@csrf_exempt
def item_list(request):
    if request.method == 'GET':
        items = Item.objects.all()
        items_data = []
        
        for item in items:
            inventory = Inventory.objects.filter(item=item).first()
            items_data.append({
                'id': item.id,
                'item_name': item.item_name,
                'price': str(item.price),
                'category': item.item_type.category_name if item.item_type else 'Uncategorized',
                'quantity': inventory.quantity if inventory else 0,
            })
            
        return JsonResponse({'items': items_data}, safe=False)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

def itemlist(request):
    return render(request , 'itemlist.html')

@csrf_exempt
def itemdelete(request):
    if request.method == 'DELETE':
        try:
            data = json.loads(request.body)
            item_id = data.get('item_id')
            item = Item.objects.get(id=item_id)
            item.delete()
            return JsonResponse({'success': True})
        except Item.DoesNotExist:
            return JsonResponse({'error': 'Item not found'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Method not allowed'}, status=405)

@csrf_exempt
def adddatacustomer(request, customer_id=None):
    if request.method == 'GET':
        customer_data = None
        
        if customer_id:
            try:
                customer = Customer.objects.get(id=customer_id)
                customer_data = {
                    'customer_name': customer.customer_name,
                    'phone': customer.phone,
                    'address': customer.address,
                    'is_edit': True
                }
            except Customer.DoesNotExist:
                pass
        
        return render(request, 'addcustomer.html', {
            'customer_data': customer_data,
            'customer_id': customer_id
        })

    elif request.method == 'POST':
        try:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                data = json.loads(request.body)
            else:
                data = request.POST

            customer_name = data.get('customer_name')
            phone = data.get('phone')
            address = data.get('address')

            if not customer_name or not phone or not address:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'All fields are required'}, status=400)
                else:
                    messages.error(request, 'All fields are required')
                    return redirect('adddatacustomer')

            customer_id = data.get('customer_id')
            
            if customer_id:
                try:
                    customer = Customer.objects.get(id=customer_id)
                    customer.customer_name = customer_name
                    customer.phone = phone
                    customer.address = address
                    customer.save()
                    
                    response_data = {
                        'success': True,
                        'message': 'Customer updated successfully!',
                        'customer_id': customer.id
                    }
                except Customer.DoesNotExist:
                    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                        return JsonResponse({'error': 'Customer not found'}, status=404)
                    else:
                        messages.error(request, 'Customer not found')
                        return redirect('adddatacustomer')
            else:
                customer = Customer.objects.create(
                    customer_name=customer_name,
                    phone=phone,
                    address=address
                )
                
                response_data = {
                    'success': True,
                    'message': 'Customer added successfully!',
                    'customer_id': customer.id
                }

            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse(response_data)
            else:
                messages.success(request, response_data['message'])
                return redirect('customer_data')

        except Exception as e:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': str(e)}, status=500)
            else:
                messages.error(request, f'An error occurred: {str(e)}')
                return redirect('adddatacustomer')

    return JsonResponse({'error': 'Method not allowed'}, status=405)

def customer_list(request):
    if request.method == 'GET':
        customers = Customer.objects.all()
        customers_data = []
        for customer in customers:
            customers_data.append({
                'id': customer.id,
                'name': customer.customer_name,
                'phone': customer.phone,
                'address': customer.address
            })
        return JsonResponse({'customers': customers_data}) 
    return JsonResponse({'error': 'Method not allowed'}, status=405)

def customer_data(request):
    return render(request,'customers.html')
    
@csrf_exempt
def delete_customer(request):
    if request.method == 'DELETE':
        try:
            data = json.loads(request.body)
            customer_id = data.get('customer_id')
            customer = Customer.objects.get(id=customer_id)
            customer.delete()
            return JsonResponse({'success': True, 'message': 'Customer deleted successfully!'})
        except Customer.DoesNotExist:
            return JsonResponse({'error': 'Customer not found'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Method not allowed'}, status=405)

@csrf_exempt
def add_purchase(request):
    if request.method == 'GET':
        return render(request, 'addpurchase.html')
    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            required_fields = ['supplier', 'items']
            if not all(field in data for field in required_fields):
                return JsonResponse({'error': 'Missing required fields'}, status=400)
            
            if not isinstance(data['items'], list) or len(data['items']) == 0:
                return JsonResponse({'error': 'No items provided'}, status=400)
            
            purchase_records = []
            inventory_updates = {}
            
            for item_data in data['items']:
                item_required_fields = ['item_id', 'quantity', 'price']
                if not all(field in item_data for field in item_required_fields):
                    return JsonResponse({'error': 'Missing item fields'}, status=400)
                
                quantity = int(item_data['quantity'])
                price = float(item_data['price'])
                
                if quantity <= 0:
                    return JsonResponse({'error': 'Quantity must be positive'}, status=400)
                
                try:
                    item = Item.objects.get(id=item_data['item_id'])
                except Item.DoesNotExist:
                    return JsonResponse({'error': f'Item with ID {item_data["item_id"]} not found'}, status=404)
                
                purchase = Purchase.objects.create(
                    item=item,
                    quantity=quantity,
                    price=price,
                    supplier=data['supplier']  )
                purchase_records.append(purchase.id)
                
                inventory, created = Inventory.objects.get_or_create(item=item)
                inventory.quantity += quantity
                inventory.save()
                inventory_updates[item.id] = inventory.quantity
            
            return JsonResponse({
                'success': True,
                'message': 'Purchase recorded!',
                'purchase_ids': purchase_records,
                'inventory_updates': inventory_updates
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Only POST requests allowed'}, status=405)

def item_list_api(request):
    search_term = request.GET.get('search', '')
    
    items = Item.objects.all()
    if search_term:
        items = items.filter(item_name__icontains=search_term)
    
    data = []
    for item in items:
        try:
            inventory = Inventory.objects.get(item=item)
            current_stock = inventory.quantity
        except Inventory.DoesNotExist:
            current_stock = 0
        
        last_purchase = Purchase.objects.filter(item=item).first()
        
        data.append({
            'id': item.id,
            'name': item.item_name,
            'current_stock': current_stock,
            'last_purchase_price': last_purchase.price if last_purchase else None
        })
    
    return JsonResponse(data, safe=False)

@csrf_exempt
def update_purchase(request, purchase_id):
    purchase = get_object_or_404(Purchase, id=purchase_id)
    
    if request.method == 'GET':
        items = Inventory.objects.all()
        return render(request, 'update_purchase.html', {
            'purchase': purchase,
            'items': items
        })
    
    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            required_fields = ['supplier', 'item_id', 'quantity', 'price', 'purchase_date']
            if not all(field in data for field in required_fields):
                return JsonResponse({'error': 'Missing required fields'}, status=400)
            
            quantity = int(data['quantity'])
            price = float(data['price'])
            
            if quantity <= 0:
                return JsonResponse({'error': 'Quantity must be positive'}, status=400)
            
            try:
                item = Item.objects.get(id=data['item_id'])
            except Item.DoesNotExist:
                return JsonResponse({'error': 'Item not found'}, status=404)
            
            with transaction.atomic():
                if purchase.item != item:
                    original_inventory = Inventory.objects.get(item=purchase.item)
                    original_inventory.quantity -= purchase.quantity
                    original_inventory.save()
                    
                    new_inventory = Inventory.objects.get(item=item)
                    new_inventory.quantity += quantity
                    new_inventory.save()
                else:
                    inventory = Inventory.objects.get(item=item)
                    quantity_diff = quantity - purchase.quantity
                    inventory.quantity += quantity_diff
                    inventory.save()
                
                purchase.supplier = data['supplier']
                purchase.item = item
                purchase.quantity = quantity
                purchase.price = price
                purchase.purchase_date = data['purchase_date']
                purchase.save()
            
            return JsonResponse({
                'success': True,
                'message': 'Purchase updated successfully!',
                'purchase_id': purchase.id
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

def PurchaseList(request):
    purchases = Purchase.objects.all().order_by('-purchase_date')

    supplier_data = Purchase.objects.values('supplier').annotate(
        item_count=Count('item',distinct=True),
        total_quantity=Sum('quantity'),
        total_amount = Sum('total_price')  
    ).order_by('supplier')
    return render(request, 'purchase_list.html', {'purchases': purchases, 'supplier_data':supplier_data})

@csrf_exempt
def purchase_delete(request):
    if request.method == 'DELETE':
        try:
            data = json.loads(request.body)
            purchase_id = data.get('purchase_id')
            
            if not purchase_id:
                return JsonResponse({'error': 'Purchase ID is required'}, status=400)
                
            purchase = Purchase.objects.get(id=purchase_id)
            purchase.delete()
            return JsonResponse({'success': True, 'message': 'Purchase deleted successfully!'})
        except Purchase.DoesNotExist:
            return JsonResponse({'error': 'Purchase not found'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Method not allowed'}, status=405)

@csrf_exempt
def add_sale(request):
    if request.method == 'GET':
        customers = Customer.objects.all()
        return render(request, 'addsales.html', {'customers': customers})
    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            required_fields = ['customer_id', 'items']
            if not all(field in data for field in required_fields):
                return JsonResponse({'error': 'Missing required fields'}, status=400)
            
            if not isinstance(data['items'], list) or len(data['items']) == 0:
                return JsonResponse({'error': 'No items provided'}, status=400)
            
            sale_records = []
            inventory_updates = {}
            
            try:
                customer = Customer.objects.get(id=data['customer_id'])
            except Customer.DoesNotExist:
                return JsonResponse({'error': 'Customer not found'}, status=404)
            
            for item_data in data['items']:
                item_required_fields = ['item_id', 'quantity', 'price']
                if not all(field in item_data for field in item_required_fields):
                    return JsonResponse({'error': 'Missing item fields'}, status=400)
                
                quantity = int(item_data['quantity'])
                price = float(item_data['price'])
                
                if quantity <= 0:
                    return JsonResponse({'error': 'Quantity must be positive'}, status=400)
                
                try:
                    item = Item.objects.get(id=item_data['item_id'])
                except Item.DoesNotExist:
                    return JsonResponse({'error': f'Item with ID {item_data["item_id"]} not found'}, status=404)
                
                inventory = Inventory.objects.get(item=item)
                if inventory.quantity < quantity:
                    return JsonResponse({'error': f'Not enough stock for {item.item_name}'}, status=400)
                
                sale = Sales.objects.create(
                    item=item,
                    customer=customer,
                    quantity=quantity,
                    price=price
                )
                sale_records.append(sale.id)
                inventory_updates[item.id] = inventory.quantity - quantity
            
            return JsonResponse({
                'success': True,
                'message': 'Sale recorded!',
                'sale_ids': sale_records,
                'inventory_updates': inventory_updates
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Only POST requests allowed'}, status=405)

def customer_list_api(request):
    search_term = request.GET.get('search', '')
    customers = Customer.objects.all()
    if search_term:
        customers = customers.filter(name__icontains=search_term)
    
    data = [{'id': c.id, 'name': c.name} for c in customers]
    return JsonResponse(data, safe=False)

def SalesList(request):
    sales = Sales.objects.all().order_by('-sale_date')
    return render(request, 'sales_list.html', {'sales': sales})

@csrf_exempt
def update_sale(request, sale_id):
    sale = get_object_or_404(Sales, id=sale_id)
    
    if request.method == 'GET':
        customers = Customer.objects.all()
        items = Inventory.objects.all()
        return render(request, 'update_sale.html', {
            'sale': sale,
            'customers': customers,
            'items': items
        })
    
    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            required_fields = ['customer_id', 'item_id', 'quantity', 'price']
            if not all(field in data for field in required_fields):
                return JsonResponse({'error': 'Missing required fields'}, status=400)
            
            quantity = int(data['quantity'])
            price = float(data['price'])
            
            if quantity <= 0:
                return JsonResponse({'error': 'Quantity must be positive'}, status=400)
            
            try:
                customer = Customer.objects.get(id=data['customer_id'])
                item = Item.objects.get(id=data['item_id'])
            except (Customer.DoesNotExist, Item.DoesNotExist) as e:
                return JsonResponse({'error': str(e)}, status=404)
            
            with transaction.atomic():
                if sale.item != item:
                    original_inventory = Inventory.objects.get(item=sale.item)
                    original_inventory.quantity += sale.quantity
                    original_inventory.save()
                    
                    new_inventory = Inventory.objects.get(item=item)
                    if new_inventory.quantity < quantity:
                        return JsonResponse({'error': 'Not enough stock for the new item'}, status=400)
                    new_inventory.quantity -= quantity
                    new_inventory.save()
                else:
                    inventory = Inventory.objects.get(item=item)
                    quantity_diff = quantity - sale.quantity
                    if inventory.quantity < quantity_diff:
                        return JsonResponse({'error': 'Not enough stock available'}, status=400)
                    inventory.quantity -= quantity_diff
                    inventory.save()
                
                sale.customer = customer
                sale.item = item
                sale.quantity = quantity
                sale.price = price
                sale.save()
            
            return JsonResponse({
                'success': True,
                'message': 'Sale updated successfully!',
                'sale_id': sale.id
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

@csrf_exempt
def sale_delete(request):
    if request.method == 'DELETE':
        try:
            data = json.loads(request.body)
            sale_id = data.get('sale_id')
            
            if not sale_id:
                return JsonResponse({'error': 'Sale ID is required'}, status=400)
                
            sale = Sales.objects.get(id=sale_id)
            
            inventory = Inventory.objects.get(item=sale.item)
            inventory.quantity += sale.quantity
            inventory.save()
            
            sale.delete()
            return JsonResponse({'success': True, 'message': 'Sale deleted successfully!'})
        except Sales.DoesNotExist:
            return JsonResponse({'error': 'Sale not found'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Method not allowed'}, status=405)