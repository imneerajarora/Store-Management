from django.urls import path
from . import views

urlpatterns = [
    path('',views.index,name='index'),
    path('categoryadd/',views.AddCategory,name='categoryadd'),
    path('delete/<int:id>/',views.deletecategory,name='deletecategory'),
    path('additem/',views.add_item,name='additem'),
    path('additem/<int:item_id>/',views.add_item,name='edit_item'),
    path('items-data/',views.item_list,name='items-data'),
    path('item-list/',views.itemlist,name='item-list'),
    path('item-delete/',views.itemdelete,name='item-delete'),
    path('add-customer/', views.adddatacustomer, name='createcustomer'),
    path('edit-customer/<int:customer_id>/', views.adddatacustomer, name='editcustomer'),
    path('customers/',views.customer_list,name='customer-list'),
    path('customer-data/',views.customer_data,name='customer_data'),
    path('delete-customer/', views.delete_customer, name='delete_customer'),
    path('add-purchase/', views.add_purchase, name='add-purchase'),
    path('api/items/', views.item_list_api, name='item-list-api'),
    path('purchases/update/<int:purchase_id>/', views.update_purchase, name='update-purchase'),
    path('purchase-list/', views.PurchaseList, name='PurchaseList'),
    path('purchases/delete/', views.purchase_delete, name='purchase-delete'),
    path('add-sale/', views.add_sale, name='add_sale'),
    path('sales-list/', views.SalesList, name='SalesList'),
    path('delete-sale/', views.sale_delete, name='sale_delete'),
    path('api/customers/', views.customer_list_api, name='customer_list_api'),
    path('update-sale/<int:sale_id>/', views.update_sale, name='update_sale'),

]
